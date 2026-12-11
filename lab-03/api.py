"""Flask API for the RSA and ECC desktop clients."""
import os

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from cipher.ecc import ECCCipher
from cipher.rsa import RSACipher

app = Flask(__name__)
rsa_cipher = RSACipher()
ecc_cipher = ECCCipher()


def json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValueError("Request body must be a JSON object.")
    return data


@app.errorhandler(ValueError)
def handle_value_error(error):
    return jsonify({"error": str(error)}), 400


@app.errorhandler(FileNotFoundError)
def handle_missing_key(error):
    return jsonify({"error": str(error)}), 400


@app.errorhandler(HTTPException)
def handle_http_error(error):
    return jsonify({"error": error.description}), error.code


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    app.logger.exception("Request failed")
    return jsonify({"error": "The request could not be completed."}), 500


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/api/rsa/generate_keys")
def rsa_generate_keys():
    rsa_cipher.generate_keys()
    return jsonify({"message": "RSA keys generated successfully."})


@app.post("/api/rsa/encrypt")
def rsa_encrypt():
    data = json_body()
    message = data.get("message")
    if not isinstance(message, str):
        raise ValueError("'message' must be a string.")
    if not message:
        raise ValueError("'message' must not be empty.")
    if data.get("key_type", "public") != "public":
        raise ValueError("RSA encryption requires key_type 'public'.")
    _, public_key = rsa_cipher.load_keys()
    return jsonify({"encrypted_message": rsa_cipher.encrypt(message, public_key)})


@app.post("/api/rsa/decrypt")
def rsa_decrypt():
    data = json_body()
    ciphertext = data.get("ciphertext", data.get("ciphertext_hex"))
    if not isinstance(ciphertext, str):
        raise ValueError("'ciphertext' must be a hexadecimal string.")
    if data.get("key_type", "private") != "private":
        raise ValueError("RSA decryption requires key_type 'private'.")
    private_key, _ = rsa_cipher.load_keys()
    return jsonify({"decrypted_message": rsa_cipher.decrypt(ciphertext, private_key)})


@app.post("/api/rsa/sign")
def rsa_sign():
    data = json_body()
    message = data.get("message")
    if not isinstance(message, str):
        raise ValueError("'message' must be a string.")
    private_key, _ = rsa_cipher.load_keys()
    return jsonify({"signature": rsa_cipher.sign(message, private_key).hex()})


@app.post("/api/rsa/verify")
def rsa_verify():
    data = json_body()
    message, signature_hex = data.get("message"), data.get("signature")
    if not isinstance(message, str) or not isinstance(signature_hex, str):
        raise ValueError("'message' and hexadecimal 'signature' are required.")
    try:
        signature = bytes.fromhex(signature_hex.strip())
    except ValueError as exc:
        raise ValueError("'signature' must be hexadecimal.") from exc
    _, public_key = rsa_cipher.load_keys()
    return jsonify({"is_verified": rsa_cipher.verify(message, signature, public_key)})


@app.get("/api/ecc/generate_keys")
def ecc_generate_keys():
    ecc_cipher.generate_keys()
    return jsonify({"message": "ECC keys generated successfully."})


@app.post("/api/ecc/sign")
def ecc_sign():
    data = json_body()
    message = data.get("message")
    if not isinstance(message, str):
        raise ValueError("'message' must be a string.")
    private_key, _ = ecc_cipher.load_keys()
    signature = ecc_cipher.sign(message, private_key)
    return jsonify({"signature": signature.hex()})


@app.post("/api/ecc/verify")
def ecc_verify():
    data = json_body()
    message, signature_hex = data.get("message"), data.get("signature")
    if not isinstance(message, str) or not isinstance(signature_hex, str):
        raise ValueError("'message' and hexadecimal 'signature' are required.")
    try:
        signature = bytes.fromhex(signature_hex.strip())
    except ValueError as exc:
        raise ValueError("'signature' must be hexadecimal.") from exc
    _, public_key = ecc_cipher.load_keys()
    return jsonify({"is_verified": ecc_cipher.verify(message, signature, public_key)})


if __name__ == "__main__":
    port = int(os.environ.get("LAB03_PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=False)
