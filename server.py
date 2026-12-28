import os, subprocess, tempfile, threading, time, wave
import transcripts
import translation
from fastapi import FastAPI, File, Form, HTTPException
from fastapi.responses import PlainTextResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware
import uvicorn

api = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
api.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])
lock = threading.Lock()
model_id = "gigaam-v4"


@api.get("/health")
def health():
    return {"model": model_id, "status": "busy" if lock.locked() else "ready"}


@api.get("/v1/models")
def models():
    return {
        "object": "list",
        "data": [{"object": "model", "id": model_id, "owned_by": "local"}],
    }


@api.post("/audio/transcriptions")
@api.post("/v1/audio/transcriptions")
def transcribe(
    file: bytes = File(),
    response_format: str = Form("json"),
    skip_translation: bool = Form(False),
):
    if len(file) > 25 * 1024**2:
        raise HTTPException(413, "Maximum 25 MiB")
    with lock, tempfile.TemporaryDirectory(dir=os.environ["XDG_RUNTIME_DIR"]) as tmp:
        try:
            pcm = subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-protocol_whitelist",
                    "pipe",
                    "-i",
                    "pipe:0",
                    "-t",
                    "301",
                    "-ac",
                    "1",
                    "-ar",
                    "16000",
                    "-f",
                    "s16le",
                    "pipe:1",
                ],
                input=file,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                check=True,
                timeout=20,
            ).stdout
        except (subprocess.SubprocessError, OSError):
            raise HTTPException(400, "Audio decoding failed")
        if len(pcm) > 300 * 32000:
            raise HTTPException(413, "Maximum 5 minutes")
        parts = []
        path = tmp + "/chunk.wav"
        while pcm:
            size = 28 * 32000
            if len(pcm) > size:
                import numpy as np

                frames = np.frombuffer(pcm[24 * 32000 : size], dtype="<i2").reshape(
                    -1, 800
                )
                size = (
                    24 * 32000
                    + int(np.square(frames.astype(float)).mean(axis=1).argmin()) * 1600
                    + 800
                )
            chunk, pcm = pcm[:size], pcm[size:]
            with wave.open(path, "wb") as f:
                f.setparams((1, 2, 16000, 0, "NONE", "NONE"))
                f.writeframes(chunk)
            parts.append(model.transcribe(path)["e2e"].text.strip())
        text = " ".join(parts).strip()
        if text:
            if not skip_translation:
                text = translation.apply(text)
            transcripts.append((time.strftime("%H:%M"), text))
        return PlainTextResponse(text) if response_format == "text" else {"text": text}


http = uvicorn.Server(
    uvicorn.Config(api, host="127.0.0.1", port=8765, access_log=False)
)


def serve():
    global model
    import torch, gigaam

    torch.set_num_threads(4)
    model = gigaam.load_model("v4_rnnt", device="cpu")
    http.run()
