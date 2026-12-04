from flask import Flask, render_template, request, abort

from cipher.caesar import CaesarCipher
from cipher.vigenere import VigenereCipher
from cipher.railfence import RailFenceCipher
from cipher.playfair import PlayfairCipher
from cipher.transposition import TranspositionCipher

app = Flask(__name__)

caesar = CaesarCipher()
vigenere = VigenereCipher()
railfence = RailFenceCipher()
playfair = PlayfairCipher()
transposition = TranspositionCipher()


def _playfair(fn):
    def run(text, key):
        matrix = playfair.create_playfair_matrix(key)
        return fn(text, matrix)
    return run


CIPHERS = {
    "caesar": {
        "title": "Caesar Cipher",
        "key_label": "Key (số nguyên)",
        "key_type": "number",
        "encrypt": lambda t, k: caesar.encrypt_text(t, int(k)),
        "decrypt": lambda t, k: caesar.decrypt_text(t, int(k)),
    },
    "vigenere": {
        "title": "Vigenère Cipher",
        "key_label": "Key (chuỗi chữ cái)",
        "key_type": "text",
        "encrypt": vigenere.vigenere_encrypt,
        "decrypt": vigenere.vigenere_decrypt,
    },
    "railfence": {
        "title": "Rail Fence Cipher",
        "key_label": "Số hàng (rails)",
        "key_type": "number",
        "encrypt": lambda t, k: railfence.rail_fence_encrypt(t, int(k)),
        "decrypt": lambda t, k: railfence.rail_fence_decrypt(t, int(k)),
    },
    "playfair": {
        "title": "Playfair Cipher",
        "key_label": "Key (chuỗi chữ cái)",
        "key_type": "text",
        "encrypt": _playfair(playfair.playfair_encrypt),
        "decrypt": _playfair(playfair.playfair_decrypt),
    },
    "transposition": {
        "title": "Transposition Cipher",
        "key_label": "Key (số cột)",
        "key_type": "number",
        "encrypt": lambda t, k: transposition.encrypt(t, int(k)),
        "decrypt": lambda t, k: transposition.decrypt(t, int(k)),
    },
}


@app.context_processor
def inject_menu():
    return {"ciphers": CIPHERS}


@app.route("/")
def index():
    return render_template("index.html", active="home")


@app.route("/<slug>", methods=["GET", "POST"])
def cipher_page(slug):
    cipher = CIPHERS.get(slug)
    if cipher is None:
        abort(404)

    ctx = {"slug": slug, "cipher": cipher, "active": slug,
           "text": None, "key": None, "result": None, "error": None, "action": None}

    if request.method == "POST":
        text = request.form.get("text", "")
        key = request.form.get("key", "")
        action = request.form.get("action", "encrypt")
        ctx.update(text=text, key=key, action=action)
        try:
            ctx["result"] = cipher[action](text, key)
        except Exception as exc:
            ctx["error"] = f"{type(exc).__name__}: {exc}"

    return render_template("cipher.html", **ctx)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=True)
