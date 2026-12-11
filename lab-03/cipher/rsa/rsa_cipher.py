"""RSA operations and PEM key storage for the coursework demo."""
from pathlib import Path

import rsa


class RSACipher:
    def __init__(self, key_dir=None):
        self.key_dir = Path(key_dir) if key_dir else Path(__file__).parent / "keys"
        self.private_key_path = self.key_dir / "privateKey.pem"
        self.public_key_path = self.key_dir / "publicKey.pem"

    def generate_keys(self, key_size=2048):
        self.key_dir.mkdir(parents=True, exist_ok=True)
        public_key, private_key = rsa.newkeys(key_size)
        self.private_key_path.write_bytes(private_key.save_pkcs1("PEM"))
        self.public_key_path.write_bytes(public_key.save_pkcs1("PEM"))
        return private_key, public_key

    def load_keys(self):
        if not self.private_key_path.is_file() or not self.public_key_path.is_file():
            raise FileNotFoundError("RSA keys do not exist. Generate a key pair first.")
        private_key = rsa.PrivateKey.load_pkcs1(self.private_key_path.read_bytes())
        public_key = rsa.PublicKey.load_pkcs1(self.public_key_path.read_bytes())
        return private_key, public_key

    def encrypt(self, message, public_key):
        payload = message.encode("utf-8")
        block_size = public_key.n.bit_length() // 8 - 11
        if block_size <= 0:
            raise ValueError("RSA key is too small for PKCS#1 v1.5 encryption.")
        return b"".join(
            rsa.encrypt(payload[offset:offset + block_size], public_key)
            for offset in range(0, len(payload), block_size)
        ).hex()

    def decrypt(self, ciphertext_hex, private_key):
        try:
            ciphertext = bytes.fromhex(ciphertext_hex.strip())
        except ValueError as exc:
            raise ValueError("Ciphertext must be hexadecimal.") from exc
        block_size = private_key.n.bit_length() // 8
        if not ciphertext or len(ciphertext) % block_size:
            raise ValueError("Ciphertext length does not match the RSA key size.")
        try:
            plaintext = b"".join(
                rsa.decrypt(ciphertext[offset:offset + block_size], private_key)
                for offset in range(0, len(ciphertext), block_size)
            )
        except rsa.DecryptionError as exc:
            raise ValueError("Ciphertext could not be decrypted with this RSA key.") from exc
        return plaintext.decode("utf-8")

    def sign(self, message, private_key):
        return rsa.sign(message.encode("utf-8"), private_key, "SHA-256")

    def verify(self, message, signature, public_key):
        try:
            return rsa.verify(message.encode("utf-8"), signature, public_key) == "SHA-256"
        except (rsa.VerificationError, ValueError, TypeError):
            return False
