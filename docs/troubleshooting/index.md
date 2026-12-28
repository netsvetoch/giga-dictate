# Giga Dictate: Troubleshooting

[en](https://netsvetoch.github.io/giga-dictate/troubleshooting/)

Test the shortcut and HTTP server separately. A successful health check says nothing about microphone input or clipboard access.

## Connection refused

Check the user service and the model download in GigaAM 4. The HTTP listener starts after the model loads. Check connectivity and disk space if setup stalls.

```sh
systemctl --user is-active giga-dictate.service
curl -sS http://127.0.0.1:8765/health
```

## No recording

Check the shortcut command and microphone input in COSMIC. The recorder uses PipeWire. For a shortcut error inspect $XDG_RUNTIME_DIR/giga-dictate/error.log locally. Check that these commands are available:

```sh
command -v giga-dictate pw-record wl-copy wtype
```

## No text appeared

If the clipboard notification appeared, focus the intended field and use its Paste action. If recognition returned nothing, try a short phrase and check the microphone level.

## Russian instead of a translation

Use the API, check automatic translation, remove skip_translation=true only if you agree to send the text, and test the provider in settings. A translation error returns the original even when transcription succeeds.

## Sources · e1ef228 · 2026-12-28

[dictate.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/dictate.py) · [local_server.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/local_server.py) · [server.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/server.py) · [translation.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/translation.py) · [packaging/giga-dictate.service](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/packaging/giga-dictate.service)
