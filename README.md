# Chatty CV

**Danial** · Linux ARM64 · CPU · автономный запуск

Контейнер определяет говорящего по видео или по видео и звуку, оценивает возрастную группу и выражение лица, читает арифметические примеры и узнаёт предметы по пяти образцам.

[Скачать образ solution.tar.gz](https://github.com/danialmukash-cell/chatty-cv-solution/releases/download/v1.0.0/solution.tar.gz) · [Данные и веса](TRAINING.md)

## Результаты

[Полный отчёт](results_template.md) · [Метрики JSON](metrics) · [Проверка Docker на ARM64](https://github.com/danialmukash-cell/chatty-cv-solution/actions/runs/51676059246)

На открытом test пройдены основные пороги точности по всем шести файлам. Взвешенная сумма показателей качества — **51.50 балла** до учёта скорости и оценки отчёта. Итоговое место определяют организаторы на скрытых данных.

| Задача | Файл ответов | Строк | Баллы задачи | Время на ПК, с |
|---|---|---:|---:|---:|
| asd_av | [asd_av.csv](answers/asd_av.csv) | 12 940 | 4.24 | 884.22 |
| asd_v | [asd_v.csv](answers/asd_v.csv) | 12 940 | 8.07 | 851.37 |
| age | [age.csv](answers/age.csv) | 10 954 | 5.88 | 692.97 |
| mood | [mood.csv](answers/mood.csv) | 2 210 | 6.21 | 225.18 |
| notebook | [notebook.csv](answers/notebook.csv) | 437 | 10.56 | 9.41 |
| teach | [teach.csv](answers/teach.csv) | 510 | 3.19 | 43.31 |

Наиболее точный результат получен для тетради — 435 из 437 примеров прочитаны целиком. Главные ограничения — задержка определения конца речи, ложное распознавание неизвестных предметов и скорость обработки лиц.

Время измерено на Windows с фоновой нагрузкой. На этом ПК возраст и эмоции превысили двойной бюджет. Скорость на Raspberry Pi 5 не проверена. Веса Light-ASD могли видеть фильмы AVA при предобучении, результаты ASD справочные.

## Запуск

Скачайте образ из релиза. В корне исходного задания с подготовленными клипами AVA выполните команду проверки организаторов.

```bash
python tools/check_submission.py solution.tar.gz
```

Для отдельного вызова на машине Linux ARM64 с Docker подойдёт следующий пример.

```bash
docker load -i solution.tar.gz
mkdir -p out
docker run --rm --network none --read-only --tmpfs /tmp:size=2g \
  --cpus 1 --memory 1g \
  -v "$PWD/data/age/test/input:/in:ro" -v "$PWD/out:/out" \
  chatty-cv-solution:latest /solution/run age /in /out/age.csv
```

Видео для `asd` готовятся отдельно по инструкции организаторов. Изображений, видео и меток заданий в репозитории и в образе нет. Веса включены в образ. Сеть и Hailo не требуются.

## Проверка сборки

[GitHub Actions](https://github.com/danialmukash-cell/chatty-cv-solution/actions/workflows/arm64.yml) проверяет контрольную сумму, загрузку образа, выполнение команд на синтетических входах и формат выхода. Это проверка совместимости. Качество и скорость на Raspberry Pi 5 оцениваются отдельно.
