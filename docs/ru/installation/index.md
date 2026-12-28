# Giga Dictate: Установка

[ru](https://netsvetoch.github.io/giga-dictate/ru/installation/)

Как настроить голосовой ввод на русском в COSMIC. Скачайте пакет для своей системы со страницы релизов на GitHub. Оставьте в папке одну версию пакета и выполните в ней команду для своего дистрибутива.

[GitHub Releases](https://github.com/netsvetoch/giga-dictate/releases/latest)

## Pop!_OS 26.04 (amd64)

Скачайте файл .deb.

```sh
sudo apt install ./giga-dictate_*_amd64.deb
```

## Arch Linux (x86_64)

Скачайте готовый пакет с расширением .pkg.tar.zst.

```sh
sudo pacman -U ./giga-dictate-bin-*.pkg.tar.zst
```

## Запустите службу от своего имени

На обеих системах понадобится несколько гигабайт свободного места. При первом запуске служба скачает около 486 МБ файлов модели. Не отключайте интернет до конца загрузки. Выполните команды без sudo.

```sh
systemctl --user daemon-reload
systemctl --user enable --now giga-dictate.service
```

## Настройте COSMIC

Откройте GigaAM 4 через меню приложений, чтобы перейти к настройкам. Добавьте апплет GigaAM 4 на панель для доступа к истории и управления сервером. Назначьте удобное сочетание клавиш для команды:

```sh
giga-dictate
```

## Исходники · e1ef228 · 2026-12-28

[README.md](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/README.md) · [site/src/Page.tsx](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/site/src/Page.tsx) · [local_server.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/local_server.py) · [packaging/giga-dictate.service](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/packaging/giga-dictate.service)
