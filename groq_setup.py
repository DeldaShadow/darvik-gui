import winreg
from PyQt5 import QtWidgets as w
from PyQt5.QtCore import QThread, pyqtSignal, Qt
import brain
import sys

NVIDIA = "--nvidia" in sys.argv
NAME = "NVIDIA" if NVIDIA else "Groq"
KEY_URL = "https://build.nvidia.com/settings/api-keys" if NVIDIA else "https://console.groq.com/keys"


class Connect(QThread):
    result = pyqtSignal(bool, str)

    def run(self):
        try:
            brain.request_plan("Say hello", self.token, NAME.upper())
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, "Environment") as env:
                winreg.SetValueEx(env, NAME.upper() + "_API_KEY", 0, winreg.REG_SZ, self.token)
                if not NVIDIA:
                    winreg.SetValueEx(env, "DARVIK_WHISPER", 0, winreg.REG_SZ, self.whisper)
        except brain.ERRORS as exc:
            code = getattr(getattr(exc, "response", None), "status_code", None)
            message = {401: "Key rejected. Check your key.", 403: "Access denied for this model.",
                       410: "Model retired. No key saved.", 429: "Rate limit reached. Try again later."}
            self.result.emit(False, message.get(code, f"Test failed ({code or 'connection or response format'}). Try again."))
        except OSError:
            self.result.emit(False, "Connected, but Windows could not save your settings.")
        else:
            self.result.emit(True, f"Connected and saved. Restart Darvik to use {NAME}.")
        finally:
            self.token = ""


class Setup(w.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"Darvik | {NAME} setup")
        self.setWindowFlag(Qt.WindowStaysOnTopHint)
        self.setMinimumWidth(450)
        layout = w.QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)
        link = w.QLabel(f'<h2>Connect Darvik to {NAME}</h2><a href="{KEY_URL}">Create a new {NAME} API key</a>')
        link.setOpenExternalLinks(True)
        layout.addWidget(link)
        row = w.QHBoxLayout()
        layout.addLayout(row)
        self.key = w.QLineEdit()
        self.key.setPlaceholderText(f"{NAME} API key")
        self.key.setEchoMode(w.QLineEdit.Password)
        row.addWidget(self.key)
        paste = w.QPushButton("Paste key")
        paste.clicked.connect(self.paste)
        row.addWidget(paste)
        self.status = w.QLabel("Copy your new key, then click Paste key.")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.key.textChanged.connect(lambda text: self.status.setText(
            "Key entered. Click Test and save." if text.strip() else "No key entered."))
        self.whisper = w.QCheckBox("Send awake voice clips to Groq Whisper with Google fallback")
        layout.addWidget(self.whisper)
        self.whisper.setVisible(not NVIDIA)
        layout.addWidget(w.QLabel("Saved in your Windows user environment, accessible to your apps."))
        save = w.QPushButton("Test and save")
        layout.addWidget(save)
        save.clicked.connect(self.save)
        self.key.returnPressed.connect(self.save)
        self.worker = Connect(self)
        self.worker.result.connect(self.done)
        self.worker.finished.connect(lambda: self.setEnabled(True))

    def paste(self):
        text = w.QApplication.clipboard().text().strip()
        self.key.setText(text)
        if not text:
            self.status.setText("Clipboard is empty. Copy the key again.")

    def save(self):
        token = self.key.text().strip()
        prefix = "nvapi-" if NVIDIA else "gsk_"
        if not token.startswith(prefix) or len(token.split()) != 1:
            self.status.setText(f"Copy only the {NAME} key beginning with {prefix} and paste again.")
            return
        self.worker.token = token
        self.worker.whisper = "1" if self.whisper.isChecked() else "0"
        self.status.setText("Testing your connection...")
        self.setEnabled(False)
        self.worker.start()

    def done(self, success, message):
        if success:
            self.key.clear()
        self.status.setText(message)

    def closeEvent(self, event):
        if self.worker.isRunning():
            event.ignore()
        else:
            event.accept()


if __name__ == "__main__":
    app = w.QApplication([])
    window = Setup()
    window.show()
    window.activateWindow()
    app.exec_()
