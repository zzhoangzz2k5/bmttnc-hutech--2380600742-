"""PyQt5 Caesar client that calls the Lab 2 Caesar API."""
import os
import shutil
import sys
from pathlib import Path
from tempfile import gettempdir

platform_plugins = Path(__file__).resolve().parent / "platforms"
if (platform_plugins / "qwindows.dll").is_file():
    plugin_path = platform_plugins
    if not str(plugin_path).isascii():
        plugin_path = Path(gettempdir()) / "lab03_qt_platforms"
        plugin_path.mkdir(parents=True, exist_ok=True)
        for plugin_file in platform_plugins.glob("*.dll"):
            shutil.copy2(plugin_file, plugin_path / plugin_file.name)
    os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = str(plugin_path)

import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox

from ui.caesar import Ui_MainWindow


class CaesarApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.api_base = os.environ.get("CAESAR_API_URL", "http://127.0.0.1:5000").rstrip("/")
        self.ui.btn_encrypt.clicked.connect(self.encrypt)
        self.ui.btn_decrypt.clicked.connect(self.decrypt)
        self.ui.btn_clear.clicked.connect(self.clear)

    def _request(self, action, payload, result_name, output_widget):
        try:
            response = requests.post(
                f"{self.api_base}/api/caesar/{action}", json=payload, timeout=5
            )
            data = response.json()
            if not response.ok:
                raise ValueError(data.get("error", f"API returned HTTP {response.status_code}"))
            output_widget.setPlainText(data[result_name])
        except (requests.RequestException, ValueError, KeyError) as exc:
            QMessageBox.critical(self, "Caesar API error", str(exc))

    def encrypt(self):
        self._request("encrypt", {
            "plain_text": self.ui.txt_plain_text.toPlainText(),
            "key": self.ui.txt_key.text().strip(),
        }, "encrypted_message", self.ui.txt_cipher_text)

    def decrypt(self):
        self._request("decrypt", {
            "cipher_text": self.ui.txt_cipher_text.toPlainText(),
            "key": self.ui.txt_key.text().strip(),
        }, "decrypted_message", self.ui.txt_plain_text)

    def clear(self):
        self.ui.txt_plain_text.clear()
        self.ui.txt_cipher_text.clear()
        self.ui.txt_key.clear()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CaesarApp()
    window.show()
    sys.exit(app.exec_())
