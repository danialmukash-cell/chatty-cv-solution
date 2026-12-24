# Данные и веса

**Danial · Chatty CV v1 · 25 декабря 2026**

## Разделение данных

Для обучения, выбора параметров и порогов использована только открытая часть `dev`. Входы `test` использованы при инференсе, разметка `test` только при оценке и разборе ошибок. Для `teach` набор из пяти примеров на класс входит в каждый запрос по условию задачи. Прототипы и коэффициенты классификатора предметов не сохраняются между запусками.

**Важная оговорка по AVA.** Мой классификатор обучался только на 12 фильмах `dev` из AVA train. Ни один из 12 фильмов `data/asd/test/manifest.tsv` в его обучение не включён. Предобученные веса Light-ASD авторы обучали на AVA. Исключение фильмов открытого `test` из авторского предобучения не подтверждено, предполагаю пересечение с AVA train. В соответствии с разделом 6 задания результаты ASD на открытом тесте считаю справочными. Веса TalkSet не использованы.

## Данные задания

| Набор | Версия, части и назначение | Условия |
|---|---|---|
| [AVA-ActiveSpeaker](https://research.google.com/ava/activespeaker.html), Roth и соавт. | Chatty CV v1, AVA train, 12 фильмов dev для калибровки обоих режимов. 12 других фильмов test для оценки | Разметка CC BY 4.0. Права на видео у правообладателей фильмов, видео не распространяются |
| [FairFace](https://github.com/joojs/fairface), Kärkkäinen и Joo | Chatty dev, 6 000 кадров train для возраста. Val только для оценки | CC BY 4.0 |
| [CREMA-D](https://github.com/CheyneyComputerScience/CREMA-D), Cao и соавт. | Chatty dev, 2 051 кадр для эмоций. Проверка с разделением по актёрам. Test содержит других актёров | ODbL для базы и DbCL для содержимого |
| CrazyBots, синтетические листы из [Chatty CV v1](https://drive.google.com/drive/folders/1z_-hItV7u-Ope8ug8OyASSWyo0t1P3bo) | 40 листов dev для сегментации и обучения символам, 60 листов test для оценки. Шрифты в образ не входят | CC BY 4.0, исходные шрифты SIL OFL 1.1 |
| [CORe50](https://vlomonaco.github.io/core50/), Lomonaco и Maltoni | Chatty dev для выбора локализации, регуляризации и порога. На test пять референсов на предмет, 510 запросов. Фон оценивается внутри входного пакета без меток запросов | CC BY 4.0 |

Источник всех перечисленных выше выборок — архив CrazyBots `chatty-cv-test-v1.zip`. SHA-256 `2883113688a6209ad56e91e31dd06601bef577c807129509ecd5beb3f770ca7e`. Размеры и лицензии выборок приведены по DATA.md и LICENSES.md организаторов.

## Готовые веса и их происхождение

| Задача | Источник и версия | Авторское обучение и мои изменения | Лицензия |
|---|---|---|---|
| ASD | [Light-ASD, pretrain_AVA_CVPR.model](https://github.com/Junhua-Liao/Light-ASD/tree/ed38c232de5efe0261dbd68627c0ade7cdfe14eb), Liao, Duan, Feng, Zhao, Yang, Chen, CVPR 2023, [статья](https://openaccess.thecvf.com/content/CVPR2023/html/Liao_A_Light_Weight_Model_for_Active_Speaker_Detection_CVPR_2023_paper.html) | AVA-ActiveSpeaker. Разложение Conv3D на пространственные и временные Conv2D, экспорт в три графа. Логистическая регрессия обучена отдельно для av и v | MIT |
| Возраст | [tinylens/age-classifier-small](https://huggingface.co/tinylens/age-classifier-small), model.safetensors | EfficientNet-B0, [timm/efficientnet_b0.ra_in1k](https://huggingface.co/timm/efficientnet_b0.ra_in1k), ImageNet-1k. [FairFace 0.25](https://huggingface.co/datasets/HuggingFaceM4/FairFace) train, 86 744 снимка с отложенными 5%, и 90 333 кропа [Open Images V7](https://storage.googleapis.com/openimages/web/index.html) train. Учитель [DINOv2 ViT-L/14](https://huggingface.co/timm/vit_large_patch14_dinov2.lvd142m) на LVD-142M с дообучением на FairFace использован авторами для дистилляции. Сам учитель в образе отсутствует. Дообучил три группы на dev | Веса Apache 2.0. FairFace CC BY 4.0, отобранные Open Images CC BY 2.0, аннотации CC BY 4.0 |
| Настроение | [OpenCV Zoo, MobileFaceNet FER](https://github.com/opencv/opencv_zoo/tree/main/models/facial_expression_recognition), facial_expression_recognition_mobilefacenet_2022july.onnx | Семь исходных эмоций. Карточка указывает оценку на RAF-DB. Полный перечень обучающих выборок и их разделение в ней не указаны. Считаю пересечение с RAF-DB возможным. Заменил классификатор и дообучил сеть на CREMA-D dev | Файлы OpenCV Zoo в этой папке под Apache 2.0 |
| Тетрадь | Собственная CNN | Обучена с нуля на символах с листов dev. Сторонних весов нет | Условия данных CrazyBots приведены выше |
| Предметы | [TorchVision MobileNetV3 Large](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.mobilenet_v3_large.html), [IMAGENET1K_V2](https://download.pytorch.org/models/mobilenet_v3_large-5c1a4163.pth) | [ImageNet-1k](https://www.image-net.org/), классификатор удалён, извлечение признаков без дообучения | [BSD-3-Clause](https://github.com/pytorch/vision/blob/v0.19.1/LICENSE) относится к коду TorchVision. Условия весов и исходных изображений проверяются отдельно |

### SHA-256 исходных весов

| Файл | SHA-256 |
|---|---|
| pretrain_AVA_CVPR.model | `d44bc3ea7baa8e0946fa3921311714a630ed8b90a1928fab0dbe30d918909317` |
| age model.safetensors | `8933491c550a7b9dcf2d7e50e7df1e5c94b014aee925444ecc26bf8a657e88ff` |
| FER MobileFaceNet | `4f61307602fc089ce20488a31d4e4614e3c9753a7d6c41578c854858b183e1a9` |
| mobilenet_v3_large-5c1a4163.pth | `5c1a416349c4cf298f2a6a5e2600ed0ee55e604713578f5e74e6bc8bcaef7997` |

## Применимость

Образ предназначен для оценки. MIT и Apache 2.0 допускают коммерческое использование при соблюдении условий, в частности сохранении уведомлений о правах и изменениях. Тексты включены в `/solution/licenses`. Лицензии кода не заменяют права на исходные данные. Для продукта требуется отдельная проверка прав на фильмы AVA, цепочки ImageNet и LVD-142M, источников FER, обязательств ODbL и согласий на обработку лиц. Возраст отражает визуальную оценку, эмоция — видимое выражение лица. Одних этих предсказаний недостаточно для проверки возраста или вывода о внутреннем состоянии человека.
