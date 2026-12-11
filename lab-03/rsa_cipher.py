"""PyQt5 RSA client for the Lab 3 API."""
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

from ui.rsa import Ui_MainWindow


class RSAApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.api_base = os.environ.get("LAB03_API_URL", "http://127.0.0.1:5000").rstrip("/")
        self.ui.btn_gen_keys.clicked.connect(self.generate_keys)
        self.ui.btn_encrypt.clicked.connect(self.encrypt)
        self.ui.btn_decrypt.clicked.connect(self.decrypt)
        self.ui.btn_sign.clicked.connect(self.sign)
        self.ui.btn_verify.clicked.connect(self.verify)

    def call_api(self, method, path, payload=None):
        response = requests.request(
            method, f"{self.api_base}{path}", json=payload, timeout=15
        )
        data = response.json()
        if not response.ok:
            raise ValueError(data.get("error", f"API returned HTTP {response.status_code}"))
        return data

    def run_action(self, action):
        try:
            action()
        except (requests.RequestException, ValueError, KeyError) as exc:
            QMessageBox.critical(self, "RSA error", str(exc))

    def generate_keys(self):
        def action():
            data = self.call_api("GET", "/api/rsa/generate_keys")
            QMessageBox.information(self, "RSA", data["message"])
        self.run_action(action)

    def encrypt(self):
        def action():
            data = self.call_api("POST", "/api/rsa/encrypt", {
                "message": self.ui.txt_plain_text.toPlainText(), "key_type": "public"
            })
            self.ui.txt_cipher_text.setPlainText(data["encrypted_message"])
        self.run_action(action)

    def decrypt(self):
        def action():
            data = self.call_api("POST", "/api/rsa/decrypt", {
                "ciphertext": self.ui.txt_cipher_text.toPlainText(), "key_type": "private"
            })
            self.ui.txt_plain_text.setPlainText(data["decrypted_message"])
        self.run_action(action)

    def sign(self):
        def action():
            data = self.call_api("POST", "/api/rsa/sign", {
                "message": self.ui.txt_info.toPlainText()
            })
            self.ui.txt_sign.setPlainText(data["signature"])
        self.run_action(action)

    def verify(self):
        def action():
            data = self.call_api("POST", "/api/rsa/verify", {
                "message": self.ui.txt_info.toPlainText(),
                "signature": self.ui.txt_sign.toPlainText().strip(),
            })
            result = "Verified successfully." if data["is_verified"] else "Verification failed."
            icon = QMessageBox.Information if data["is_verified"] else QMessageBox.Warning
            QMessageBox(icon, "RSA", result, QMessageBox.Ok, self).exec_()
        self.run_action(action)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RSAApp()
    window.show()
    sys.exit(app.exec_())
