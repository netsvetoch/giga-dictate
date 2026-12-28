import sys, threading, subprocess, pathlib
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon, QPainter, QColor, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon
from server import serve, lock, events, http

app = QApplication(sys.argv)
app.setApplicationName("GigaAM 4")
app.setQuitOnLastWindowClosed(False)
tray = QSystemTrayIcon()
menu = QMenu()
status = menu.addAction("")
status.setEnabled(False)


def copy(text):
    subprocess.run(
        [str(pathlib.Path(__file__).parent / "usr/bin/wl-copy")],
        input=text.encode(),
        check=True,
    )


url = "http://127.0.0.1:8765/v1"
menu.addAction("Копировать адрес API", lambda: copy(url))
menu.addSeparator()
menu.addAction("История · нажмите, чтобы скопировать").setEnabled(False)
empty = menu.addAction("Пока нет расшифровок")
empty.setEnabled(False)
items = []


def clear():
    for item in items:
        menu.removeAction(item)
        item.deleteLater()
    items.clear()
    empty.setVisible(True)
    erase.setEnabled(False)


erase = menu.addAction("Очистить историю", clear)
erase.setEnabled(False)
menu.addSeparator()
menu.addAction("Остановить сервер и выйти", app.quit)
tray.setContextMenu(menu)
worker = threading.Thread(target=serve, daemon=True)
worker.start()
previous = None


def refresh():
    global previous
    if not worker.is_alive():
        state = ("Сервер остановлен", "#ee4444")
    elif http.started:
        state = (
            ("Распознаю…", "#ffaf32")
            if lock.locked()
            else ("Сервер готов · 8765", "#39cc85")
        )
    else:
        state = ("Запуск сервера…", "#8994aa")
    if previous != state:
        previous = state
        status.setText(state[0])
        tray.setToolTip("GigaAM 4 · " + state[0])
        pix = QPixmap(64, 64)
        pix.fill(Qt.transparent)
        p = QPainter(pix)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(state[1]))
        p.drawEllipse(2, 2, 60, 60)
        p.setBrush(QColor("#142033"))
        for i, h in enumerate((12, 26, 40, 22, 14)):
            p.drawRoundedRect(13 + i * 8, 32 - h // 2, 6, h, 3, 3)
        p.end()
        tray.setIcon(QIcon(pix))
    while not events.empty():
        stamp, text = events.get()
        label = " ".join(text.split()).replace("&", "&&")
        action = menu.addAction(
            stamp + "  " + label[:57] + ("…" if len(label) > 57 else "")
        )
        action.triggered.connect(lambda checked=False, value=text: copy(value))
        menu.insertAction(items[0] if items else empty, action)
        items.insert(0, action)
        empty.setVisible(False)
        erase.setEnabled(True)
        if len(items) > 10:
            old = items.pop()
            menu.removeAction(old)
            old.deleteLater()


timer = QTimer()
timer.timeout.connect(refresh)
timer.start(1000)
refresh()
tray.show()
sys.exit(app.exec())
