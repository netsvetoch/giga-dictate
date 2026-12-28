import asyncio, pathlib, subprocess, threading
from dbus_next import Variant as V, Message, MessageType, PropertyAccess
from dbus_next.aio import MessageBus
from dbus_next.service import ServiceInterface, dbus_property, method, signal
import server

read = lambda f: dbus_property(access=PropertyAccess.READ)(f)
state = "Запуск…"
history = {}
revision = 1
done = asyncio.Event()


class Icon(ServiceInterface):
    @read
    def ItemIsMenu(self) -> "b":
        return True

    @read
    def Menu(self) -> "o":
        return "/MenuBar"

    @read
    def Id(self) -> "s":
        return "gigaam4"

    @read
    def Title(self) -> "s":
        return "GigaAM 4"

    @read
    def Category(self) -> "s":
        return "ApplicationStatus"

    @read
    def Status(self) -> "s":
        return "Active"

    @read
    def IconName(self) -> "s":
        return "/usr/share/icons/Cosmic/scalable/devices/audio-input-microphone-symbolic.svg"

    @read
    def IconThemePath(self) -> "s":
        return ""

    @read
    def IconPixmap(self) -> "a(iiay)":
        return []

    @read
    def ToolTip(self) -> "(sa(iiay)ss)":
        return ["", [], "GigaAM 4", state]

    @signal()
    def NewIcon(self):
        pass

    @signal()
    def NewToolTip(self):
        pass


def copy(text):
    subprocess.run(
        [str(pathlib.Path(__file__).parent / "usr/bin/wl-copy")],
        input=text.encode(),
        check=True,
    )


class Menu(ServiceInterface):
    @signal()
    def LayoutUpdated(self) -> "ui":
        return [revision, 0]

    @method()
    def GetLayout(self, parent: "i", depth: "i", names: "as") -> "u(ia{sv}av)":
        rows = []

        def add(key, label, enabled=True):
            rows.append(
                V(
                    "(ia{sv}av)",
                    [
                        key,
                        {
                            "label": V("s", label),
                            "enabled": V("b", enabled),
                            "visible": V("b", True),
                        },
                        [],
                    ],
                )
            )

        def separator(key):
            rows.append(
                V(
                    "(ia{sv}av)",
                    [key, {"type": V("s", "separator"), "visible": V("b", True)}, []],
                )
            )

        add(1, "GigaAM 4 · " + state, False)
        add(2, "Копировать адрес API")
        separator(7)
        add(3, "История · нажмите для копирования", False)
        for key, (stamp, text) in reversed(history.items()):
            label = " ".join(text.split())
            add(key, stamp + "  " + label[:54] + ("…" if len(label) > 54 else ""))
        if not history:
            add(4, "Пока нет расшифровок", False)
        separator(8)
        add(5, "Очистить историю", bool(history))
        separator(9)
        add(6, "Остановить сервер и выйти")
        return [revision, [0, {"children-display": V("s", "submenu")}, rows]]

    @method()
    def AboutToShow(self, id: "i") -> "b":
        return False

    @method()
    def Event(self, id: "i", event: "s", data: "v", stamp: "u"):
        global revision
        if event != "clicked":
            return
        if id == 2:
            copy("http://127.0.0.1:8765/v1")
        elif id in history:
            copy(history[id][1])
        elif id == 5:
            history.clear()
            revision += 1
            self.LayoutUpdated()
        elif id == 6:
            done.set()


async def main():
    global state, revision
    bus = await MessageBus().connect()
    icon = Icon("org.kde.StatusNotifierItem")
    menu = Menu("com.canonical.dbusmenu")
    bus.export("/StatusNotifierItem", icon)
    bus.export("/MenuBar", menu)
    watcher = "org.kde.StatusNotifierWatcher"
    response = await bus.call(
        Message(
            destination=watcher,
            path="/StatusNotifierWatcher",
            interface=watcher,
            member="RegisterStatusNotifierItem",
            signature="s",
            body=[bus.unique_name],
        )
    )
    if response.message_type == MessageType.ERROR:
        raise RuntimeError(response.body)
    worker = threading.Thread(target=server.serve, daemon=True)
    worker.start()
    key = 10
    while not done.is_set():
        old = state
        changed = False
        if not worker.is_alive():
            state = "Сервер остановлен"
        elif server.http.started:
            state = "Распознаю…" if server.lock.locked() else "Сервер готов · 8765"
        while not server.events.empty():
            history[key] = server.events.get()
            key += 1
            if len(history) > 10:
                del history[min(history)]
            changed = True
        if state != old:
            icon.NewToolTip()
        if changed or state != old:
            revision += 1
            menu.LayoutUpdated()
        await asyncio.sleep(0.1)


if __name__ == "__main__":
    asyncio.run(main())
