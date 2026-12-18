import os
import tkinter as tk
from tkinter import scrolledtext, messagebox
from cryptography.hazmat.primitives.asymmetric import dh
from cryptography.hazmat.primitives import serialization


class DHKeyPairUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Lab 04 - Câu 02: Diffie-Hellman Key Pair")
        self.root.geometry("620x440")

        btn_frame = tk.Frame(root, padx=10, pady=10)
        btn_frame.pack(fill=tk.X)

        self.server_btn = tk.Button(
            btn_frame,
            text="1. Generate Server Key (server_public_key.pem)",
            command=self.run_server_key_gen,
        )
        self.server_btn.pack(side=tk.LEFT, padx=(0, 8))

        self.client_btn = tk.Button(
            btn_frame,
            text="2. Derive Shared Secret (Client)",
            command=self.run_client_derive,
        )
        self.client_btn.pack(side=tk.LEFT)

        self.output = scrolledtext.ScrolledText(root, wrap=tk.WORD, state=tk.DISABLED)
        self.output.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

    def log(self, text):
        self.output.config(state=tk.NORMAL)
        self.output.insert(tk.END, text + "\n")
        self.output.see(tk.END)
        self.output.config(state=tk.DISABLED)

    def run_server_key_gen(self):
        try:
            self.log("[Server] Generating DH parameters (2048-bit)...")
            self.root.update()
            parameters = dh.generate_parameters(generator=2, key_size=2048)
            private_key = parameters.generate_private_key()
            public_key = private_key.public_key()

            pem_path = os.path.join(os.path.dirname(__file__), "server_public_key.pem")
            with open(pem_path, "wb") as f:
                f.write(
                    public_key.public_bytes(
                        encoding=serialization.Encoding.PEM,
                        format=serialization.PublicFormat.SubjectPublicKeyInfo,
                    )
                )
            self.log(f"[Server] Saved public key to: {pem_path}\n")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def run_client_derive(self):
        pem_path = os.path.join(os.path.dirname(__file__), "server_public_key.pem")
        if not os.path.exists(pem_path):
            messagebox.showwarning("Missing File", "Please generate server_public_key.pem first.")
            return
        try:
            with open(pem_path, "rb") as f:
                server_public_key = serialization.load_pem_public_key(f.read())

            parameters = server_public_key.parameters()
            private_key = parameters.generate_private_key()
            shared_secret = private_key.exchange(server_public_key)

            self.log("[Client] Derived Shared Secret (hex):")
            self.log(shared_secret.hex() + "\n")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))


if __name__ == "__main__":
    root = tk.Tk()
    app = DHKeyPairUI(root)
    root.mainloop()
