import fcntl, os, pathlib, signal, subprocess as sp, sys, tempfile, time, traceback

base = pathlib.Path(__file__).parent
os.environ["PATH"] = str(base / "usr/bin") + ":" + os.environ["PATH"]
os.umask(0o077)
runtime = pathlib.Path(os.environ["XDG_RUNTIME_DIR"]) / "giga-dictate"
runtime.mkdir(exist_ok=True)


def notify(text):
    sp.run(["notify-send", "-t", "2500", "GigaAM 4", text])


def recognize(path):
    import torch, gigaam

    torch.set_num_threads(4)
    model = gigaam.load_model("v4_rnnt", device="cpu")
    return model.transcribe(str(path))["e2e"].text.strip()


def main():
    lock = (runtime / "lock").open("a")
    stop = runtime / "stop"
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        stop.touch()
        return
    stop.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(dir=runtime) as folder:
        wav = pathlib.Path(folder) / "speech.wav"
        with sp.Popen(
            [
                "pw-record",
                "--rate=16000",
                "--channels=1",
                "--format=s16",
                "--sample-count=448000",
                str(wav),
            ]
        ) as proc:
            try:
                start = time.monotonic()
                print("recording", flush=True)
                notify("Запись до 28 секунд. Для остановки нажмите микрофон в трее")
                while not stop.exists() and time.monotonic() - start < 28:
                    if proc.poll() == 0:
                        break
                    if proc.returncode is not None:
                        raise RuntimeError("PipeWire")
                    time.sleep(0.05)
            finally:
                proc.send_signal(signal.SIGINT)
                if proc.wait(timeout=3) != 0 and not wav.exists():
                    raise RuntimeError("PipeWire")
        print("busy", flush=True)
        notify("Распознаю… Оставьте курсор в поле ввода")
        text = recognize(wav)
    if not text:
        notify("Не удалось разобрать речь")
        return
    sp.run(["wl-copy"], input=text.encode(), check=True)
    time.sleep(0.12)
    sp.run(["wtype", "-M", "ctrl", "-k", "v", "-m", "ctrl"], check=True)
    notify("Текст в буфере. Если вставка не сработала, нажмите Ctrl+V")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(recognize(sys.argv[1]))
    else:
        try:
            main()
        except Exception:
            with (runtime / "error.log").open("w") as log:
                traceback.print_exc(file=log)
            notify("Ошибка диктовки. См. $XDG_RUNTIME_DIR/giga-dictate/error.log")
