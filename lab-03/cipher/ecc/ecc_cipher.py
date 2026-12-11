"""ECDSA operations and PEM key storage for the coursework demo."""
from hashlib import sha256
from pathlib import Path

import ecdsa


class ECCCipher:
    def __init__(self, key_dir=None):
        self.key_dir = Path(key_dir) if key_dir else Path(__file__).parent / "keys"
        self.private_key_path = self.key_dir / "privateKey.pem"
        self.public_key_path = self.key_dir / "publicKey.pem"

    def generate_keys(self):
        self.key_dir.mkdir(parents=True, exist_ok=True)
        private_key = ecdsa.SigningKey.generate(curve=ecdsa.NIST256p)
        public_key = private_key.get_verifying_key()
        self.private_key_path.write_bytes(private_key.to_pem())
        self.public_key_path.write_bytes(public_key.to_pem())
        return private_key, public_key

    def load_keys(self):
        if not self.private_key_path.is_file() or not self.public_key_path.is_file():
            raise FileNotFoundError("ECC keys do not exist. Generate a key pair first.")
        private_key = ecdsa.SigningKey.from_pem(self.private_key_path.read_bytes())
        public_key = ecdsa.VerifyingKey.from_pem(self.public_key_path.read_bytes())
        return private_key, public_key

    def sign(self, message, private_key):
        return private_key.sign_deterministic(message.encode("utf-8"), hashfunc=sha256)

    def verify(self, message, signature, public_key):
        try:
            return public_key.verify(signature, message.encode("utf-8"), hashfunc=sha256)
        except (ecdsa.BadSignatureError, ValueError, TypeError):
            return False
