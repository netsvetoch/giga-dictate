# Giga Dictate: Translation and privacy

[en](https://netsvetoch.github.io/giga-dictate/privacy/)

GigaAM 4 recognizes Russian speech locally on the CPU. The shortcut and the local server use temporary audio files. What happens to the text depends on how you dictate.

## Keep text local

The shortcut puts Russian text on the clipboard and pastes it into the active application. Choose that application carefully. For server requests leave automatic translation off (the default), or send skip_translation=true with each file.

## Translate API results

In GigaAM 4 translation settings, connect a provider, select a model and target language, test the translation and enable automatic translation. The server sends recognized text to that provider. A remote provider receives it over the network. Audio stays local. If translation fails, the server returns the original.

## Local history

The server saves up to ten recent nonempty results with the time in history.json, including translated results. Skipping translation still allows history. The shortcut does not write to this history. Local programs can call the server without credentials.

## Other connections

First start downloads the model. The Pop!_OS package also checks GitHub for updates after login and daily. To disable background update checks:

```sh
systemctl --user mask --now giga-dictate-update.timer
```

## Sources · e1ef228 · 2026-12-28

[dictate.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/dictate.py) · [server.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/server.py) · [transcripts.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/transcripts.py) · [translation.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/translation.py) · [applet/src/bin/giga-settings.rs](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/applet/src/bin/giga-settings.rs) · [README.md](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/README.md)
