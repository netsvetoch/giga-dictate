# Giga Dictate: Решение проблем

[ru](https://netsvetoch.github.io/giga-dictate/ru/troubleshooting/)

Проверяйте команду диктовки и HTTP-сервер по отдельности. Ответ сервера о готовности ничего не говорит о работе микрофона и буфера обмена.

## Сервер не отвечает

Проверьте состояние службы и ход загрузки модели в GigaAM 4. Сервер начинает принимать запросы только после загрузки модели. Если загрузка остановилась, проверьте интернет и свободное место на диске.

```sh
systemctl --user is-active giga-dictate.service
curl -sS http://127.0.0.1:8765/health
```

## Запись не начинается

Проверьте команду для сочетания клавиш и выбранный микрофон в COSMIC. Для записи используется PipeWire. При ошибке диктовки посмотрите на своём компьютере файл $XDG_RUNTIME_DIR/giga-dictate/error.log. Проверьте доступность команд:

```sh
command -v giga-dictate pw-record wl-copy wtype
```

## Текст не вставился

Если появилось уведомление о том, что текст в буфере, поставьте курсор в нужное поле и выберите «Вставить». Если программа не разобрала речь, проверьте уровень сигнала микрофона и повторите короткую фразу.

## Вместо перевода пришёл русский текст

Используйте API и проверьте, включён ли автоматический перевод. Уберите skip_translation=true, только если согласны отправить текст провайдеру. Проверьте перевод в настройках. Даже при успешном распознавании сервер вернёт оригинал, если перевести его не удалось.

## Исходники · e1ef228 · 2026-12-28

[dictate.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/dictate.py) · [local_server.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/local_server.py) · [server.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/server.py) · [translation.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/translation.py) · [packaging/giga-dictate.service](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/packaging/giga-dictate.service)
