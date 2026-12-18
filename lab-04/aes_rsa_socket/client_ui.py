import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Util.Padding import pad, unpad


class AesRsaChatUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Lab 04 - Câu 01: AES-RSA Socket Chat")
        self.root.geometry("520x460")

        self.client_socket = None
        self.aes_key = None
        self.connected = False

        # Top connection bar
        top_frame = tk.Frame(root, padx=10, pady=8)
        top_frame.pack(fill=tk.X)

        tk.Label(top_frame, text="Host:").pack(side=tk.LEFT)
        self.host_entry = tk.Entry(top_frame, width=14)
        self.host_entry.insert(0, "localhost")
        self.host_entry.pack(side=tk.LEFT, padx=4)

        tk.Label(top_frame, text="Port:").pack(side=tk.LEFT)
        self.port_entry = tk.Entry(top_frame, width=6)
        self.port_entry.insert(0, "12345")
        self.port_entry.pack(side=tk.LEFT, padx=4)

        self.connect_btn = tk.Button(top_frame, text="Connect", command=self.connect_to_server, width=10)
        self.connect_btn.pack(side=tk.LEFT, padx=6)

        # Chat log
        self.chat_area = scrolledtext.ScrolledText(root, state=tk.DISABLED, wrap=tk.WORD, height=18)
        self.chat_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=4)

        # Message input
        bottom_frame = tk.Frame(root, padx=10, pady=8)
        bottom_frame.pack(fill=tk.X)

        self.msg_entry = tk.Entry(bottom_frame)
        self.msg_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        self.msg_entry.bind("<Return>", lambda _e: self.send_message())

        self.send_btn = tk.Button(bottom_frame, text="Send", command=self.send_message, width=10, state=tk.DISABLED)
        self.send_btn.pack(side=tk.RIGHT)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def append_log(self, text):
        self.chat_area.config(state=tk.NORMAL)
        self.chat_area.insert(tk.END, text + "\n")
        self.chat_area.see(tk.END)
        self.chat_area.config(state=tk.DISABLED)

    @staticmethod
    def encrypt_message(key, message):
        cipher = AES.new(key, AES.MODE_CBC)
        ciphertext = cipher.encrypt(pad(message.encode(), AES.block_size))
        return cipher.iv + ciphertext

    @staticmethod
    def decrypt_message(key, encrypted_message):
        iv = encrypted_message[:AES.block_size]
        ciphertext = encrypted_message[AES.block_size:]
        cipher = AES.new(key, AES.MODE_CBC, iv)
        return unpad(cipher.decrypt(ciphertext), AES.block_size).decode()

    def connect_to_server(self):
        if self.connected:
            return
        host = self.host_entry.get().strip()
        try:
            port = int(self.port_entry.get().strip())
        except ValueError:
            messagebox.showerror("Error", "Port must be an integer.")
            return

        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((host, port))

            client_key = RSA.generate(2048)
            _server_public_key = RSA.import_key(self.client_socket.recv(2048))
            self.client_socket.send(client_key.publickey().export_key(format='PEM'))

            encrypted_aes_key = self.client_socket.recv(2048)
            cipher_rsa = PKCS1_OAEP.new(client_key)
            self.aes_key = cipher_rsa.decrypt(encrypted_aes_key)

            self.connected = True
            self.connect_btn.config(state=tk.DISABLED)
            self.send_btn.config(state=tk.NORMAL)
            self.append_log(f"[System] Connected to {host}:{port} (AES-RSA ready)")

            threading.Thread(target=self.receive_messages, daemon=True).start()
        except Exception as exc:
            messagebox.showerror("Connection Failed", str(exc))

    def receive_messages(self):
        while self.connected:
            try:
                encrypted_message = self.client_socket.recv(1024)
                if not encrypted_message:
                    break
                decrypted = self.decrypt_message(self.aes_key, encrypted_message)
                self.root.after(0, self.append_log, f"Other: {decrypted}")
            except Exception:
                break
        self.connected = False

    def send_message(self):
        if not self.connected:
            return
        message = self.msg_entry.get().strip()
        if not message:
            return
        self.msg_entry.delete(0, tk.END)
        try:
            encrypted = self.encrypt_message(self.aes_key, message)
            self.client_socket.send(encrypted)
            self.append_log(f"Me: {message}")
            if message == "exit":
                self.on_close()
        except Exception as exc:
            messagebox.showerror("Send Error", str(exc))

    def on_close(self):
        self.connected = False
        if self.client_socket:
            try:
                self.client_socket.close()
            except Exception:
                pass
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = AesRsaChatUI(root)
    root.mainloop()
