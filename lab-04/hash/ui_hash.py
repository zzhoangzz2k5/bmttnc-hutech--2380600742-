import hashlib
import tkinter as tk
from tkinter import ttk, scrolledtext
from Crypto.Hash import SHA3_256


class HashUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Lab 04 - Câu 03: Hash Functions")
        self.root.geometry("580x360")

        top = tk.Frame(root, padx=10, pady=10)
        top.pack(fill=tk.X)

        tk.Label(top, text="Input Text:").pack(anchor=tk.W)
        self.input_entry = tk.Entry(top)
        self.input_entry.pack(fill=tk.X, pady=(4, 8))

        ctrl = tk.Frame(top)
        ctrl.pack(fill=tk.X)

        tk.Label(ctrl, text="Algorithm:").pack(side=tk.LEFT)
        self.algo_var = tk.StringVar(value="MD5")
        self.algo_combo = ttk.Combobox(
            ctrl,
            textvariable=self.algo_var,
            values=["MD5", "SHA-256", "SHA-3", "BLAKE2", "All"],
            state="readonly",
            width=12,
        )
        self.algo_combo.pack(side=tk.LEFT, padx=8)

        tk.Button(ctrl, text="Compute Hash", command=self.compute_hash).pack(side=tk.LEFT)

        self.result_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, state=tk.DISABLED)
        self.result_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

    def compute_hash(self):
        text = self.input_entry.get()
        data = text.encode("utf-8")
        algo = self.algo_var.get()

        results = []
        if algo in ("MD5", "All"):
            results.append(f"MD5:     {hashlib.md5(data).hexdigest()}")
        if algo in ("SHA-256", "All"):
            results.append(f"SHA-256: {hashlib.sha256(data).hexdigest()}")
        if algo in ("SHA-3", "All"):
            h = SHA3_256.new()
            h.update(data)
            results.append(f"SHA-3:   {h.hexdigest()}")
        if algo in ("BLAKE2", "All"):
            results.append(f"BLAKE2:  {hashlib.blake2b(data, digest_size=64).hexdigest()}")

        self.result_area.config(state=tk.NORMAL)
        self.result_area.delete("1.0", tk.END)
        self.result_area.insert(tk.END, "\n".join(results))
        self.result_area.config(state=tk.DISABLED)


if __name__ == "__main__":
    root = tk.Tk()
    app = HashUI(root)
    root.mainloop()
