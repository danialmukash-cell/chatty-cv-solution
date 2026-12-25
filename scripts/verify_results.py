"""Проверяет, что опубликованные ответы, метрики и таблицы не противоречат друг другу.

Разметка открытого test не публикуется, поэтому сами метрики здесь не пересчитываются.
Проверяется всё, что можно проверить без неё: формат и ключи ответов, порог решения ASD,
арифметика тетради, баллы по порогам, матрицы ошибок и таблицы в документах.

    python scripts/verify_results.py            # код возврата 1, если есть расхождения

Нужен только Python 3.9+, без сторонних пакетов.
"""

from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

COLUMNS = {
    "asd_av": ["clip_id", "t_s", "face_id", "score", "speaking"],
    "asd_v": ["clip_id", "t_s", "face_id", "score", "speaking"],
    "age": ["id", "age_group"],
    "mood": ["id", "mood"],
    "notebook": ["sheet", "line", "text", "correct"],
    "teach": ["id", "label"],
}
KEY_SIZE = {"asd_av": 3, "asd_v": 3, "age": 1, "mood": 1, "notebook": 2, "teach": 1}
LABELS = {
    "age": {"child", "teen", "adult"},
    "mood": {"calm", "happy", "sad", "angry"},
    "teach": {f"item{i:02}" for i in range(1, 13)} | {"unknown"},
}
ASD_THRESHOLD = 0.22
DOCUMENTS = ("README.md", "results_template.md")
EQUATION = re.compile(r"(\d+)([-+*:])(\d+)=(\d+)")


def points(metric: dict) -> float:
    """6 баллов на пороге, 10 на цели, дальше линейно. Ниже порога 0."""
    value, threshold, target = metric["value"], metric["threshold"], metric["target"]
    passed = value >= threshold if metric["op"] == ">=" else value <= threshold
    return 6 + 4 * (value - threshold) / (target - threshold) if passed else 0.0


def equation_holds(text: str) -> bool | None:
    match = EQUATION.fullmatch(text)
    if not match:
        return None
    a, op, b, result = int(match[1]), match[2], int(match[3]), int(match[4])
    if op == ":":
        return b != 0 and a == b * result
    return {"+": a + b, "-": a - b, "*": a * b}[op] == result


def expected_rows(task: str, details: dict) -> int:
    if task == "teach":
        return details["known items"] + details["unknown items"]
    return details[{"notebook": "lines", "age": "items", "mood": "items"}.get(task, "rows")]


def check_answers(task: str, header: list[str], rows: list[list[str]], details: dict) -> list[str]:
    errors = []
    if header != COLUMNS[task]:
        return [f"столбцы {header}, ожидались {COLUMNS[task]}"]
    broken = [i for i, row in enumerate(rows, 2) if len(row) != len(header)]
    if broken:
        return [f"неверное число полей в строке {broken[0]} (всего таких {len(broken)})"]

    if len(rows) != expected_rows(task, details):
        errors.append(f"строк {len(rows)}, в метриках {expected_rows(task, details)}")
    repeated = [key for key, n in Counter(tuple(r[: KEY_SIZE[task]]) for r in rows).items() if n > 1]
    if repeated:
        errors.append(f"повторяются ключи, например {repeated[0]}")

    if task in LABELS:
        unknown = {row[1] for row in rows} - LABELS[task]
        if unknown:
            errors.append(f"недопустимые метки {sorted(unknown)}")
    if task.startswith("asd"):
        for i, row in enumerate(rows, 2):
            score = float(row[3])
            if not 0 <= score <= 1 or row[4] != str(int(score >= ASD_THRESHOLD)):
                errors.append(f"строка {i}: score {row[3]} не соответствует speaking {row[4]}")
                break
    if task == "notebook":
        for i, row in enumerate(rows, 2):
            holds = equation_holds(row[2])
            if holds is None or row[3] != str(int(holds)):
                errors.append(f"строка {i}: {row[2]} помечено как {row[3]}")
                break

    confusion = details.get("confusion (truth -> predicted: count)")
    if confusion:
        predicted = Counter()
        for pair, count in confusion.items():
            predicted[pair.split(" -> ")[1]] += count
        answered = Counter(row[1] for row in rows)
        if predicted != answered:
            errors.append(f"матрица ошибок даёт {dict(predicted)}, в ответах {dict(answered)}")
    return errors


def check_metrics(report: dict) -> list[str]:
    errors = []
    computed = [points(m) for m in report["metrics"]]
    for metric, value in zip(report["metrics"], computed):
        if abs(value - metric["points"]) > 1e-6:
            errors.append(f"{metric['metric']}: баллы {metric['points']}, по формуле {value:.5f}")
        if (value > 0) != (metric["verdict"] == "PASS"):
            errors.append(f"{metric['metric']}: вердикт {metric['verdict']} не соответствует порогу")
    mean = sum(computed) / len(computed)
    if abs(mean - report["task_points"]) > 1e-6:
        errors.append(f"task_points {report['task_points']}, среднее {mean:.5f}")
    return errors


def check_document(text: str, task: str, rows: int, task_points: float) -> list[str]:
    row = re.search(rf"^\| {task} \|[^|]*\|([^|]*)\|([^|]*)\|", text, re.MULTILINE)
    if not row:
        return [f"нет строки таблицы для {task}"]
    shown_rows, shown_points = int(re.sub(r"\s", "", row[1])), row[2].strip()
    errors = []
    if shown_rows != rows:
        errors.append(f"в таблице {shown_rows} строк, в файле {rows}")
    if shown_points != f"{task_points:.2f}":
        errors.append(f"в таблице {shown_points} балла, в метриках {task_points:.2f}")
    return errors


def verify(root: Path) -> dict[str, list[str]]:
    """Возвращает расхождения по каждой задаче. Пустые списки означают, что всё сошлось."""
    documents = {name: (root / name).read_text(encoding="utf-8") for name in DOCUMENTS}
    result = {}
    for task in COLUMNS:
        report = json.loads((root / "metrics" / f"{task}.json").read_text(encoding="utf-8"))
        with (root / "answers" / f"{task}.csv").open(encoding="utf-8", newline="") as stream:
            header, *rows = csv.reader(stream)
        errors = [f"answers: {e}" for e in check_answers(task, header, rows, report["details"])]
        errors += [f"metrics: {e}" for e in check_metrics(report)]
        for name, text in documents.items():
            errors += [f"{name}: {e}" for e in check_document(text, task, len(rows), report["task_points"])]
        result[task] = errors
    return result


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    result = verify(Path(__file__).resolve().parent.parent)
    for task, errors in result.items():
        print(f"{'FAIL' if errors else 'ok  '} {task}")
        for error in errors:
            print(f"     {error}")
    return int(any(result.values()))


if __name__ == "__main__":
    sys.exit(main())
