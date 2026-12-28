import asyncio
import transcripts
import json
import os
import pathlib
import threading
import server
import translation
import local_server

socket = pathlib.Path(os.environ["XDG_RUNTIME_DIR"]) / "giga-panel.sock"


async def client(reader, writer):
    try:
        cmd = await asyncio.wait_for(reader.readline(), 1)
        if cmd == b"clear\n":
            transcripts.clear()
        status = "Loading model…"
        if server.http.started:
            status = "Transcribing…" if server.lock.locked() else "Server ready · 8765"
        try:
            c = translation.load()
            label = c["language"] if c["enabled"] else "Off"
            if c["enabled"] and translation.status:
                label = translation.status
        except Exception:
            label = "Invalid settings"
        writer.write(
            json.dumps([status, transcripts.read(), label], ensure_ascii=False).encode()
        )
        await writer.drain()
    finally:
        writer.close()


async def main():
    os.umask(0o077)
    socket.unlink(missing_ok=True)
    try:
        local_server.setup()
    except (OSError, ValueError) as exc:
        # Avoid systemd's restart loop when offline or out of space.
        local_server.ERROR.write_text(str(exc))
        print(f"Model setup failed: {exc}", flush=True)
        return
    worker = threading.Thread(target=server.serve, daemon=True)
    worker.start()
    async with await asyncio.start_unix_server(client, socket):
        while worker.is_alive():
            await asyncio.sleep(1)
        raise RuntimeError("GigaAM server stopped")


if __name__ == "__main__":
    asyncio.run(main())
