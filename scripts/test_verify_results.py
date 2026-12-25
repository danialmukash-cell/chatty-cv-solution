"""python -m unittest discover -s scripts -v

Каждый тест портит копию опубликованных файлов и ждёт, что проверка это заметит.
"""

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from verify_results import equation_holds, points, verify

ROOT = Path(__file__).resolve().parent.parent


class VerifyResults(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        for name in ("answers", "metrics"):
            shutil.copytree(ROOT / name, self.root / name)
        for name in ("README.md", "results_template.md"):
            shutil.copy(ROOT / name, self.root / name)

    def replace(self, name, old, new):
        path = self.root / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def assertOnlyFails(self, task, fragment):
        failed = {name: errors for name, errors in verify(self.root).items() if errors}
        self.assertEqual(list(failed), [task])
        self.assertIn(fragment, " ".join(failed[task]))

    def test_published_files_are_consistent(self):
        self.assertFalse(any(verify(self.root).values()))

    def test_changed_label_breaks_the_confusion_matrix(self):
        self.replace("answers/age.csv", "000b441fa5,child", "000b441fa5,adult")
        self.assertOnlyFails("age", "матрица ошибок")

    def test_unknown_label(self):
        self.replace("answers/teach.csv", "001376d61c,item11", "001376d61c,item99")
        self.assertOnlyFails("teach", "недопустимые метки")

    def test_wrong_arithmetic_verdict(self):
        self.replace("answers/notebook.csv", "8*7=48,0", "8*7=48,1")
        self.assertOnlyFails("notebook", "8*7=48")

    def test_speaking_flag_must_follow_the_threshold(self):
        self.replace("answers/asd_v.csv", "0.6233466,1", "0.6233466,0")
        self.assertOnlyFails("asd_v", "speaking")

    def test_missing_and_repeated_rows(self):
        path = self.root / "answers/mood.csv"
        lines = path.read_text(encoding="utf-8").splitlines()
        path.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
        self.assertOnlyFails("mood", "строк 2209")
        path.write_text("\n".join(lines[:-1] + [lines[1]]) + "\n", encoding="utf-8")
        self.assertOnlyFails("mood", "повторяются ключи")

    def test_edited_points(self):
        path = self.root / "metrics/teach.json"
        report = json.loads(path.read_text(encoding="utf-8"))
        report["metrics"][1]["points"] = 6.0
        path.write_text(json.dumps(report), encoding="utf-8")
        self.assertOnlyFails("teach", "по формуле 0.00000")

    def test_table_in_the_readme(self):
        self.replace("README.md", "| 10.56 |", "| 10.96 |")
        self.assertOnlyFails("notebook", "README.md")


class Scoring(unittest.TestCase):
    def test_points_at_threshold_target_and_below(self):
        metric = {"op": "<=", "threshold": 0.4, "target": 0.2}
        self.assertAlmostEqual(points({**metric, "value": 0.4}), 6)
        self.assertAlmostEqual(points({**metric, "value": 0.2}), 10)
        self.assertEqual(points({**metric, "value": 0.41}), 0)

    def test_equations(self):
        self.assertTrue(equation_holds("12:4=3"))
        self.assertFalse(equation_holds("12:0=3"))
        self.assertIsNone(equation_holds("12+=3"))


if __name__ == "__main__":
    unittest.main()
