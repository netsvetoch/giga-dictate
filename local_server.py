"""First-run model setup and the COSMIC settings service bridge."""

import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.request

CACHE = Path.home() / ".cache/gigaam"
ERROR = Path(os.environ.get("XDG_RUNTIME_DIR", str(CACHE))) / "giga-setup-error"
URL = "https://cdn.chatwm.opensmodel.sberdevices.ru/GigaAM/"
FILES = {
    "v4_rnnt.ckpt": (
        486368170,
        "3b44d3f09af3619e5a36efa86debc2807158e077457d41f683b9155ca7bd5f19",
    ),
    "v4_rnnt_e2e_tokenizer.model": (
        14686,
        "f547bcb38e071694ef1ddb25d9d40c86b4ab88cd0b16ab9fd52f27dd52c48e39",
    ),
    "v4_rnnt_raw_tokenizer.model": (
        15374,
        "dcbe2598d1b374065091832970593a06065d498a43fbb1787de73e180d0556bc",
    ),
}


def size(path):
    try:
        return path.stat().st_size
    except FileNotFoundError:
        return 0


def setup():
    CACHE.mkdir(parents=True, exist_ok=True)
    with (CACHE / ".setup.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        ERROR.unlink(missing_ok=True)
        for name, (length, digest) in FILES.items():
            path = CACHE / name
            if size(path) == length:
                with path.open("rb") as src:
                    if hashlib.file_digest(src, "sha256").hexdigest() == digest:
                        continue
            part = CACHE / (name + ".part")
            try:
                h = hashlib.sha256()
                with (
                    urllib.request.urlopen(URL + name, timeout=45) as src,
                    part.open("wb") as dst,
                ):
                    while chunk := src.read(256 * 1024):
                        if dst.tell() + len(chunk) > length:
                            raise ValueError(f"Unexpected size: {name}")
                        dst.write(chunk)
                        h.update(chunk)
                if h.hexdigest() != digest:
                    raise ValueError(f"Verification failed: {name}")
                part.replace(path)
            finally:
                part.unlink(missing_ok=True)


def systemctl(*args):
    result = subprocess.run(
        ["systemctl", "--user", *args, "giga-dictate.service"],
        capture_output=True,
        text=True,
        timeout=8,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Service command failed")
    return result.stdout


def status():
    props = systemctl(
        "show",
        "-p",
        "ActiveState,MainPID,UnitFileState,CPUUsageNSec,MemoryCurrent,LoadState",
    )
    data = dict(line.split("=", 1) for line in props.splitlines())
    if data["LoadState"] != "loaded":
        raise RuntimeError("GigaAM service is not installed.")
    state = data["ActiveState"]
    running = state in ("active", "activating")
    installed = all(size(CACHE / n) == length for n, (length, _) in FILES.items())
    model = "Installed · 464 MiB" if installed else "Not installed"
    label = {"inactive": "Stopped", "deactivating": "Stopping…"}.get(
        state, state.capitalize()
    )
    detail = ""
    if running:
        label = "Loading model…"
        done = size(CACHE / "v4_rnnt.ckpt.part")
        if not installed or done:
            label = "Preparing model…"
            model = f"{done / 1048576:.0f} / 464 MiB" if done else "Preparing…"
        else:
            try:
                with urllib.request.urlopen(
                    "http://127.0.0.1:8765/health", timeout=0.4
                ) as resp:
                    health = json.load(resp)
                if health.get("model") == "gigaam-v4":
                    label = "Transcribing…" if health["status"] == "busy" else "Ready"
            except (OSError, ValueError):
                pass
    elif ERROR.exists():
        label = "Setup failed"
        detail = ERROR.read_text()[:240]
        model = "Retry required"
        installed = False
    memory = data["MemoryCurrent"]
    return dict(
        state=label,
        detail=detail,
        running=running,
        enabled=data["UnitFileState"] == "enabled",
        installed=installed,
        model=model,
        pid=int(data["MainPID"]),
        time=time.monotonic(),
        cpu=int(data["CPUUsageNSec"]) / 1e9 if data["CPUUsageNSec"].isdigit() else 0,
        memory=f"{int(memory) / 1048576:.0f} MiB"
        if running and memory.isdigit()
        else "—",
    )


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "download":
        setup()
    else:
        error = ""
        try:
            if cmd in ("start", "restart", "stop", "enable", "disable"):
                systemctl("--no-block", cmd)
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
            error = str(exc)
        try:
            print(json.dumps(dict(status(), error=error)))
        except Exception as exc:
            print(json.dumps({"error": str(exc)}))
