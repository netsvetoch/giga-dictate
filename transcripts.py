import json
import os
from pathlib import Path
import tempfile
import threading

folder = (
    Path(os.getenv("XDG_STATE_HOME") or Path.home() / ".local/state") / "giga-dictate"
)
folder.mkdir(mode=0o700, parents=True, exist_ok=True)
path = folder / "history.json"
lock = threading.Lock()


def read():
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))[:10]


def save(rows):
    with tempfile.NamedTemporaryFile(
        dir=folder, mode="w", encoding="utf-8", delete=False
    ) as tmp:
        json.dump(rows[:10], tmp, ensure_ascii=False)
        tmp.flush()
        os.fsync(tmp.fileno())
    os.replace(tmp.name, path)


def append(row):
    with lock:
        save([row, *read()])


def clear():
    with lock:
        path.unlink(missing_ok=True)
