# Giga Dictate: Local API

[en](https://netsvetoch.github.io/giga-dictate/api/)

Use the HTTP server from a local program. Client base URL: http://127.0.0.1:8765/v1. Model: gigaam-v4. No API key is required. Keep the service on loopback.

[OpenAPI 3.0.3](https://netsvetoch.github.io/giga-dictate/openapi.json)

## Check readiness

GET /health returns model and status (ready or busy). GET /v1/models lists the single local model.

```sh
curl -sS http://127.0.0.1:8765/health
curl -sS http://127.0.0.1:8765/v1/models
```

## Transcribe a file

Put a Russian recording named speech.wav in the current directory. Send the file as multipart/form-data. This example bypasses translation. The JSON result has one string field, text. Nonempty results enter local history.

```sh
curl -sS -F file=@speech.wav -F skip_translation=true http://127.0.0.1:8765/v1/audio/transcriptions
```

## Get plain text

The shorter POST path is an alias. Only response_format=text selects plain text. Other values return JSON. Omitting skip_translation allows the server to send text to the configured provider if translation is enabled.

```sh
curl -sS -F file=@speech.wav -F skip_translation=true -F response_format=text http://127.0.0.1:8765/audio/transcriptions
```

## Limits and errors

The server processes one transcription at a time. FFmpeg decodes to 16 kHz mono. The server splits longer audio near quiet points between 24 and 28 seconds. HTTP 413 means over 25 MiB or over five minutes. HTTP 400 can mean malformed multipart data (such as a missing boundary) or an audio decoding error. HTTP 422 can indicate a missing file or invalid boolean. Check detail in the JSON response.

## Sources · e1ef228 · 2026-12-28

[server.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/server.py) · [translation.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/translation.py) · [transcripts.py](https://github.com/netsvetoch/giga-dictate/blob/e1ef228ac3a578640208364793f356f11321a17a/transcripts.py)
