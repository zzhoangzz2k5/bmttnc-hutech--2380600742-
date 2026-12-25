import base64
import os
import socket
import ssl
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, "blockchain"))
from blockchain import Blockchain  # noqa: E402


class Lab05App:
    """Desktop UI integrating Lab 05 exercises: Base64, SSL, Blockchain, Steganography."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Lab 05 - Ứng dụng Bảo mật")
        self.root.geometry("760x560")

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self._build_base64_tab()
        self._build_ssl_tab()
        self._build_blockchain_tab()
        self._build_stego_tab()

    # ------------------------------------------------------------------
    # Tab 1: Base64
    # ------------------------------------------------------------------
    def _build_base64_tab(self) -> None:
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="Base64")

        ttk.Label(frame, text="Thông tin đầu vào:").pack(anchor=tk.W)
        self.b64_input = scrolledtext.ScrolledText(frame, height=5)
        self.b64_input.pack(fill=tk.X, pady=(4, 10))

        btn_row = ttk.Frame(frame)
        btn_row.pack(fill=tk.X, pady=4)
        ttk.Button(btn_row, text="Mã hóa & Lưu data.txt", command=self._b64_encrypt).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_row, text="Giải mã từ data.txt", command=self._b64_decrypt_file).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_row, text="Giải mã ô đầu vào", command=self._b64_decrypt_input).pack(side=tk.LEFT)

        ttk.Label(frame, text="Kết quả:").pack(anchor=tk.W, pady=(10, 0))
        self.b64_output = scrolledtext.ScrolledText(frame, height=8)
        self.b64_output.pack(fill=tk.BOTH, expand=True, pady=(4, 0))

    def _b64_encrypt(self) -> None:
        text = self.b64_input.get("1.0", tk.END).rstrip("\n")
        encoded = base64.b64encode(text.encode("utf-8")).decode("utf-8")
        data_path = os.path.join(BASE_DIR, "base64", "data.txt")
        with open(data_path, "w", encoding="utf-8") as f:
            f.write(encoded)
        self.b64_output.delete("1.0", tk.END)
        self.b64_output.insert(tk.END, encoded)
        messagebox.showinfo("Base64", f"Đã mã hóa và ghi vào {data_path}")

    def _b64_decrypt_file(self) -> None:
        data_path = os.path.join(BASE_DIR, "base64", "data.txt")
        try:
            with open(data_path, "r", encoding="utf-8") as f:
                encoded = f.read().strip()
            decoded = base64.b64decode(encoded).decode("utf-8")
            self.b64_output.delete("1.0", tk.END)
            self.b64_output.insert(tk.END, decoded)
        except Exception as exc:
            messagebox.showerror("Lỗi Base64", str(exc))

    def _b64_decrypt_input(self) -> None:
        encoded = self.b64_input.get("1.0", tk.END).strip()
        try:
            decoded = base64.b64decode(encoded).decode("utf-8")
            self.b64_output.delete("1.0", tk.END)
            self.b64_output.insert(tk.END, decoded)
        except Exception as exc:
            messagebox.showerror("Lỗi Base64", str(exc))

    # ------------------------------------------------------------------
    # Tab 2: SSL
    # ------------------------------------------------------------------
    def _build_ssl_tab(self) -> None:
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="SSL Chat")

        self.ssl_server_running = False
        self.ssl_server_socket = None
        self.ssl_clients = []
        self.ssl_client_socket = None

        ctrl = ttk.Frame(frame)
        ctrl.pack(fill=tk.X, pady=(0, 8))
        self.btn_start_srv = ttk.Button(ctrl, text="Khởi động SSL Server", command=self._ssl_start_server)
        self.btn_start_srv.pack(side=tk.LEFT, padx=(0, 8))
        self.btn_connect_cli = ttk.Button(ctrl, text="Kết nối SSL Client", command=self._ssl_connect_client)
        self.btn_connect_cli.pack(side=tk.LEFT)

        self.ssl_log = scrolledtext.ScrolledText(frame, height=14, state=tk.DISABLED)
        self.ssl_log.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        send_row = ttk.Frame(frame)
        send_row.pack(fill=tk.X)
        self.ssl_msg_var = tk.StringVar()
        ssl_entry = ttk.Entry(send_row, textvariable=self.ssl_msg_var)
        ssl_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        ssl_entry.bind("<Return>", lambda _e: self._ssl_send())
        ttk.Button(send_row, text="Gửi", command=self._ssl_send).pack(side=tk.LEFT)

    def _ssl_append_log(self, text: str) -> None:
        def _update() -> None:
            self.ssl_log.configure(state=tk.NORMAL)
            self.ssl_log.insert(tk.END, text + "\n")
            self.ssl_log.see(tk.END)
            self.ssl_log.configure(state=tk.DISABLED)

        self.root.after(0, _update)

    def _ssl_start_server(self) -> None:
        if self.ssl_server_running:
            return
        cert_file = os.path.join(BASE_DIR, "ssl", "certificates", "server-cert.crt")
        key_file = os.path.join(BASE_DIR, "ssl", "certificates", "server-key.key")
        if not (os.path.exists(cert_file) and os.path.exists(key_file)):
            messagebox.showerror("SSL", "Không tìm thấy server-cert.crt hoặc server-key.key")
            return

        self.ssl_server_running = True
        self.btn_start_srv.configure(state=tk.DISABLED)

        def _serve() -> None:
            try:
                srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                srv.bind(("localhost", 12345))
                srv.listen(5)
                self.ssl_server_socket = srv
                self._ssl_append_log("[Server] Đang chờ kết nối SSL tại localhost:12345...")

                context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                context.load_cert_chain(certfile=cert_file, keyfile=key_file)

                while self.ssl_server_running:
                    client_sock, _ = srv.accept()
                    ssl_sock = context.wrap_socket(client_sock, server_side=True)
                    threading.Thread(target=self._ssl_handle_client, args=(ssl_sock,), daemon=True).start()
            except Exception as exc:
                self._ssl_append_log(f"[Server] Lỗi: {exc}")

        threading.Thread(target=_serve, daemon=True).start()

    def _ssl_handle_client(self, client_sock: ssl.SSLSocket) -> None:
        self.ssl_clients.append(client_sock)
        peer = client_sock.getpeername()
        self._ssl_append_log(f"[Server] Đã kết nối với: {peer}")
        try:
            while True:
                data = client_sock.recv(1024)
                if not data:
                    break
                msg = data.decode("utf-8")
                self._ssl_append_log(f"[Server] Nhận: {msg}")
                for c in list(self.ssl_clients):
                    if c != client_sock:
                        try:
                            c.send(data)
                        except Exception:
                            if c in self.ssl_clients:
                                self.ssl_clients.remove(c)
        except Exception:
            pass
        finally:
            if client_sock in self.ssl_clients:
                self.ssl_clients.remove(client_sock)
            client_sock.close()
            self._ssl_append_log(f"[Server] Đã ngắt kết nối: {peer}")

    def _ssl_connect_client(self) -> None:
        if self.ssl_client_socket is not None:
            return
        try:
            raw_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            ssl_sock = context.wrap_socket(raw_sock, server_hostname="localhost")
            ssl_sock.connect(("localhost", 12345))
            self.ssl_client_socket = ssl_sock
            self.btn_connect_cli.configure(state=tk.DISABLED)
            self._ssl_append_log("[Client] Đã kết nối SSL tới localhost:12345")

            def _recv() -> None:
                try:
                    while True:
                        data = ssl_sock.recv(1024)
                        if not data:
                            break
                        self._ssl_append_log(f"[Client] Nhận: {data.decode('utf-8')}")
                except Exception:
                    pass
                finally:
                    try:
                        ssl_sock.close()
                    except Exception:
                        pass

                    def _reset_ui() -> None:
                        self.ssl_client_socket = None
                        self.btn_connect_cli.configure(state=tk.NORMAL)

                    self.root.after(0, _reset_ui)
                    self._ssl_append_log("[Client] Kết nối đã đóng.")

            threading.Thread(target=_recv, daemon=True).start()
        except Exception as exc:
            messagebox.showerror("SSL Client", str(exc))

    def _ssl_send(self) -> None:
        msg = self.ssl_msg_var.get().strip()
        if not msg or self.ssl_client_socket is None:
            return
        try:
            self.ssl_client_socket.send(msg.encode("utf-8"))
            self._ssl_append_log(f"[Client] Gửi: {msg}")
            self.ssl_msg_var.set("")
        except Exception as exc:
            messagebox.showerror("SSL Send", str(exc))

    # ------------------------------------------------------------------
    # Tab 3: Blockchain
    # ------------------------------------------------------------------
    def _build_blockchain_tab(self) -> None:
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="Blockchain")

        self.chain_obj = Blockchain()

        tx_row = ttk.Frame(frame)
        tx_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(tx_row, text="Sender:").pack(side=tk.LEFT)
        self.tx_sender = ttk.Entry(tx_row, width=12)
        self.tx_sender.insert(0, "Alice")
        self.tx_sender.pack(side=tk.LEFT, padx=(4, 8))

        ttk.Label(tx_row, text="Receiver:").pack(side=tk.LEFT)
        self.tx_receiver = ttk.Entry(tx_row, width=12)
        self.tx_receiver.insert(0, "Bob")
        self.tx_receiver.pack(side=tk.LEFT, padx=(4, 8))

        ttk.Label(tx_row, text="Amount:").pack(side=tk.LEFT)
        self.tx_amount = ttk.Entry(tx_row, width=8)
        self.tx_amount.insert(0, "10")
        self.tx_amount.pack(side=tk.LEFT, padx=(4, 8))

        ttk.Button(tx_row, text="Thêm giao dịch", command=self._bc_add_tx).pack(side=tk.LEFT)

        btn_row = ttk.Frame(frame)
        btn_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Button(btn_row, text="Mine Block mới", command=self._bc_mine).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_row, text="Kiểm tra hợp lệ", command=self._bc_validate).pack(side=tk.LEFT)

        self.bc_output = scrolledtext.ScrolledText(frame, height=16)
        self.bc_output.pack(fill=tk.BOTH, expand=True)
        self._bc_refresh()

    def _bc_add_tx(self) -> None:
        try:
            amount = float(self.tx_amount.get())
            idx = self.chain_obj.add_transaction(self.tx_sender.get(), self.tx_receiver.get(), amount)
            messagebox.showinfo("Blockchain", f"Giao dịch sẽ được thêm vào Block #{idx}")
        except ValueError:
            messagebox.showerror("Blockchain", "Amount phải là số.")

    def _bc_mine(self) -> None:
        prev = self.chain_obj.get_previous_block()
        proof = self.chain_obj.proof_of_work(prev.proof)
        self.chain_obj.add_transaction("Genesis", "Miner", 1)
        self.chain_obj.create_block(proof, prev.hash)
        self._bc_refresh()

    def _bc_validate(self) -> None:
        valid = self.chain_obj.is_chain_valid(self.chain_obj.chain)
        messagebox.showinfo("Blockchain", f"Is Blockchain Valid: {valid}")

    def _bc_refresh(self) -> None:
        self.bc_output.delete("1.0", tk.END)
        for block in self.chain_obj.chain:
            self.bc_output.insert(
                tk.END,
                f"Block #{block.index}\n"
                f"Timestamp: {block.timestamp}\n"
                f"Transactions: {block.transactions}\n"
                f"Proof: {block.proof}\n"
                f"Previous Hash: {block.previous_hash}\n"
                f"Hash: {block.hash}\n"
                f"-----------------------------\n",
            )

    # ------------------------------------------------------------------
    # Tab 4: Steganography
    # ------------------------------------------------------------------
    def _build_stego_tab(self) -> None:
        frame = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(frame, text="Giấu tin trong ảnh")

        path_row = ttk.Frame(frame)
        path_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(path_row, text="Đường dẫn ảnh:").pack(side=tk.LEFT)
        self.stego_path = ttk.Entry(path_row)
        self.stego_path.insert(0, os.path.join(BASE_DIR, "img-hidden", "image.jpg"))
        self.stego_path.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8)
        ttk.Button(path_row, text="Chọn ảnh...", command=self._stego_browse).pack(side=tk.LEFT)

        ttk.Label(frame, text="Thông điệp cần giấu:").pack(anchor=tk.W)
        self.stego_msg = ttk.Entry(frame)
        self.stego_msg.pack(fill=tk.X, pady=(4, 8))

        btn_row = ttk.Frame(frame)
        btn_row.pack(fill=tk.X, pady=(0, 8))
        ttk.Button(btn_row, text="Giấu tin (Encode)", command=self._stego_encode).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_row, text="Giải mã (Decode)", command=self._stego_decode).pack(side=tk.LEFT)

        ttk.Label(frame, text="Kết quả giải mã:").pack(anchor=tk.W)
        self.stego_output = scrolledtext.ScrolledText(frame, height=10)
        self.stego_output.pack(fill=tk.BOTH, expand=True, pady=(4, 0))

    def _stego_browse(self) -> None:
        chosen = filedialog.askopenfilename(
            initialdir=os.path.join(BASE_DIR, "img-hidden"),
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")],
        )
        if chosen:
            self.stego_path.delete(0, tk.END)
            self.stego_path.insert(0, chosen)

    def _stego_encode(self) -> None:
        image_path = self.stego_path.get().strip()
        message = self.stego_msg.get()
        if not image_path or not message:
            messagebox.showwarning("Steganography", "Vui lòng chọn ảnh và nhập thông điệp.")
            return
        try:
            img = Image.open(image_path).convert("RGB")
            width, height = img.size
            data_bytes = message.encode("utf-8") + b"\x00"
            binary_message = "".join(format(b, "08b") for b in data_bytes)
            if len(binary_message) > width * height * 3:
                messagebox.showerror("Steganography", "Thông điệp quá dài so với kích thước ảnh.")
                return
            data_index = 0
            for row in range(height):
                for col in range(width):
                    pixel = list(img.getpixel((col, row)))
                    for ch in range(3):
                        if data_index < len(binary_message):
                            pixel[ch] = (pixel[ch] & ~1) | int(binary_message[data_index])
                            data_index += 1
                    img.putpixel((col, row), tuple(pixel))
                    if data_index >= len(binary_message):
                        break
                if data_index >= len(binary_message):
                    break

            out_path = os.path.join(os.path.dirname(image_path), "encoded_image.png")
            img.save(out_path)
            self.stego_path.delete(0, tk.END)
            self.stego_path.insert(0, out_path)
            messagebox.showinfo("Steganography", f"Đã lưu ảnh giấu tin tại:\n{out_path}")
        except Exception as exc:
            messagebox.showerror("Steganography", str(exc))

    def _stego_decode(self) -> None:
        image_path = self.stego_path.get().strip()
        if not image_path:
            return
        try:
            img = Image.open(image_path).convert("RGB")
            width, height = img.size
            raw_bytes = bytearray()
            bit_buffer = ""
            done = False
            for row in range(height):
                for col in range(width):
                    pixel = img.getpixel((col, row))
                    for ch in range(3):
                        bit_buffer += str(pixel[ch] & 1)
                        if len(bit_buffer) == 8:
                            byte_val = int(bit_buffer, 2)
                            bit_buffer = ""
                            if byte_val == 0:
                                done = True
                                break
                            raw_bytes.append(byte_val)
                    if done:
                        break
                if done:
                    break
            self.stego_output.delete("1.0", tk.END)
            self.stego_output.insert(tk.END, raw_bytes.decode("utf-8", errors="replace"))
        except Exception as exc:
            messagebox.showerror("Steganography", str(exc))


if __name__ == "__main__":
    app_root = tk.Tk()
    Lab05App(app_root)
    app_root.mainloop()
