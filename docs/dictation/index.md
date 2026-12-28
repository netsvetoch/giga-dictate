# Giga Dictate: Dictation

[en](https://netsvetoch.github.io/giga-dictate/dictation/)

Use the giga-dictate shortcut to insert a short Russian phrase at the cursor. Try it in an empty document first.

## Start and stop

Click in the text field. Press the shortcut once, say “Перенесём встречу на пятницу” and press again. Recording stops automatically after 28 seconds.

## Wait for the paste

Keep the field focused. After recording, GigaAM 4 loads on the CPU and recognizes the phrase. The command replaces your clipboard with the result and sends Ctrl+V. Save anything you need from the clipboard beforehand.

## Dictate another sentence

Wait for the previous result before starting again. Each run loads its own model. Once the files are available, the shortcut works without the HTTP server. For translation or longer recordings, use the API.

## Sources · e1ef228 · 2026-12-28

[dictate.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/dictate.py) · [packaging/giga-dictate](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/packaging/giga-dictate) · [server.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/server.py)
