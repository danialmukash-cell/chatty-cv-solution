# Chatty CV

**Danial** · Linux ARM64 · CPU · автономный запуск

Контейнер определяет говорящего по видео или по видео и звуку, оценивает возрастную группу и выражение лица, читает арифметические примеры и узнаёт предметы по пяти образцам.

[Скачать образ solution.tar.gz](https://github.com/danialmukash-cell/chatty-cv-solution/releases/download/v1.0.0/solution.tar.gz) · [Данные и веса](TRAINING.md)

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
