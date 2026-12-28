# Giga Dictate: Локальный API

[ru](https://netsvetoch.github.io/giga-dictate/ru/api/)

К HTTP-серверу можно обратиться из локальной программы. Базовый адрес для клиента: http://127.0.0.1:8765/v1. Модель: gigaam-v4. Ключ API не нужен. Не открывайте доступ к серверу из сети.

[OpenAPI 3.0.3](https://netsvetoch.github.io/giga-dictate/openapi.json)

## Проверка готовности

GET /health возвращает имя модели и состояние: ready — готов, busy — занят. GET /v1/models выдаёт список из одной локальной модели.

```sh
curl -sS http://127.0.0.1:8765/health
curl -sS http://127.0.0.1:8765/v1/models
```

## Распознавание файла

Положите запись русской речи под именем speech.wav в текущую папку. Отправьте файл в формате multipart/form-data. В этом примере перевод отключён для одного запроса. В ответе JSON одно строковое поле text. Непустой результат попадёт в локальную историю.

```sh
curl -sS -F file=@speech.wav -F skip_translation=true http://127.0.0.1:8765/v1/audio/transcriptions
```

## Ответ в виде текста

Короткий путь для POST ведёт к тому же обработчику. Только response_format=text даёт обычный текст. При остальных значениях вернётся JSON. Если убрать skip_translation и включить перевод на сервере, текст уйдёт выбранному провайдеру.

```sh
curl -sS -F file=@speech.wav -F skip_translation=true -F response_format=text http://127.0.0.1:8765/audio/transcriptions
```

## Ограничения и ошибки

Сервер обрабатывает записи по очереди. FFmpeg преобразует звук в моно с частотой 16 кГц. Длинную запись сервер делит на фрагменты, выбирая тихий участок между 24-й и 28-й секундами. Код 413 означает, что файл больше 25 МиБ или запись длиннее пяти минут. Код 400 возможен при ошибке разбора формы multipart/form-data (например, если не указан разделитель boundary) или декодирования звука. Код 422 может означать, что в запросе нет файла или неверно задано логическое значение. Подробности — в поле detail ответа JSON.

## Исходники · e1ef228 · 2026-12-28

[server.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/server.py) · [translation.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/translation.py) · [transcripts.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/transcripts.py)
