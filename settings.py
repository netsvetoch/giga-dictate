import sys
from urllib.error import HTTPError
from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QCheckBox,
    QPushButton,
    QLabel,
    QHBoxLayout,
    QVBoxLayout,
)
import translation as tr


class Test(QThread):
    result = Signal(str)

    def run(self):
        try:
            message = tr.translate("Доброе утро!", self.config)
        except HTTPError as e:
            message = f"HTTP {e.code} · Check the URL, model and API key."
        except Exception:
            message = "Test failed. Check the server and model."
        self.result.emit(message[:250])


class Settings(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GigaAM 4 · Translation")
        self.resize(500, 370)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(14)
        c = tr.load()
        self.original = c
        self.enabled = QCheckBox("Automatically translate transcripts")
        self.enabled.setChecked(c["enabled"])
        layout.addWidget(self.enabled)
        form = QFormLayout()
        form.setSpacing(10)
        layout.addLayout(form)
        self.url = QLineEdit(c["url"])
        self.url.setPlaceholderText("http://127.0.0.1:1234/v1")
        self.key = QLineEdit(c["key"])
        self.key.setEchoMode(QLineEdit.Password)
        self.key.setPlaceholderText("Optional for local servers")
        self.url.textEdited.connect(lambda _: self.key.clear())
        self.model = QLineEdit(c["model"])
        self.model.setPlaceholderText("Chat model ID")
        self.lang = QComboBox()
        self.lang.setEditable(True)
        self.lang.addItems(
            [
                "English",
                "Russian",
                "German",
                "French",
                "Spanish",
                "Italian",
                "Portuguese",
                "Ukrainian",
                "Polish",
                "Chinese",
                "Japanese",
                "Korean",
                "Turkish",
                "Arabic",
            ]
        )
        self.lang.setCurrentText(c["language"])
        for name, widget in [
            ("OpenAI-compatible URL", self.url),
            ("API key", self.key),
            ("Model", self.model),
            ("Translate to", self.lang),
        ]:
            form.addRow(name, widget)
        notice = QLabel(
            "Only text is sent to this server. History saves the returned text. The API key is stored locally in a user-only file. Changing the URL clears the key."
        )
        notice.setWordWrap(True)
        layout.addWidget(notice)
        self.message = QLabel()
        self.message.setWordWrap(True)
        self.message.setTextFormat(Qt.PlainText)
        layout.addWidget(self.message)
        buttons = QHBoxLayout()
        layout.addLayout(buttons)
        self.test = QPushButton("Test translation")
        self.test.clicked.connect(self.check)
        buttons.addWidget(self.test)
        buttons.addStretch()
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        buttons.addWidget(cancel)
        save = QPushButton("Save")
        save.clicked.connect(self.save)
        save.setDefault(True)
        buttons.addWidget(save)

    def config(self):
        base = (
            self.original
            if self.url.text().strip() == self.original["url"]
            else {"profiles": self.original.get("profiles", {}), "custom_url": True}
        )
        return base | dict(
            enabled=self.enabled.isChecked(),
            url=self.url.text().strip(),
            key=self.key.text().strip(),
            model=self.model.text().strip(),
            language=self.lang.currentText().strip(),
        )

    def check(self):
        c = self.config()
        try:
            tr.validate(c)
        except ValueError as e:
            self.message.setText(str(e))
            return
        self.message.setText("Translating “Доброе утро!”…")
        self.test.setEnabled(False)
        self.worker = Test(self)
        self.worker.config = c
        self.worker.result.connect(self.message.setText)
        self.worker.finished.connect(lambda: self.test.setEnabled(True))
        self.worker.start()

    def save(self):
        try:
            tr.save(self.config())
        except (ValueError, OSError) as e:
            self.message.setText(str(e))
            return
        self.accept()

    def done(self, result):
        if self.test.isEnabled():
            super().done(result)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    dialog = Settings()
    dialog.show()
    sys.exit(app.exec())
