import base64
import json

import structlog
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

logger = structlog.get_logger()


class EncryptionService:
    def __init__(self) -> None:
        self._fernet = None

    @property
    def fernet(self) -> Fernet:
        if self._fernet is None:
            from config import settings

            key = settings.fernet_secret_key
            if not key:
                logger.warning("fernet_key_missing", msg="Generating ephemeral Fernet key – NOT for production")
                key = Fernet.generate_key().decode("utf-8")
            self._fernet = Fernet(key.encode("utf-8") if isinstance(key, str) else key)
        return self._fernet

    def generate_election_keys(self) -> tuple[str, str]:
        private_key = rsa.generate_private_key(public_exponent=65537, key_size=4096)
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        ).decode("utf-8")
        public_pem = private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode("utf-8")
        return public_pem, private_pem

    def encrypt_vote_payload(self, public_pem: str, payload: dict) -> str:
        public_key = serialization.load_pem_public_key(public_pem.encode("utf-8"))
        plaintext = json.dumps(payload).encode("utf-8")
        ciphertext = public_key.encrypt(
            plaintext,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        return base64.b64encode(ciphertext).decode("utf-8")

    def decrypt_vote_payload(self, private_pem: str, encrypted_payload: str) -> dict:
        private_key = serialization.load_pem_private_key(private_pem.encode("utf-8"), password=None)
        ciphertext = base64.b64decode(encrypted_payload)
        plaintext = private_key.decrypt(
            ciphertext,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        return json.loads(plaintext.decode("utf-8"))

    def encrypt_embedding(self, embedding: list[float]) -> str:
        return self.fernet.encrypt(json.dumps(embedding).encode("utf-8")).decode("utf-8")

    def decrypt_embedding(self, encrypted_embedding: str) -> list[float]:
        return json.loads(self.fernet.decrypt(encrypted_embedding.encode("utf-8")).decode("utf-8"))

    def encrypt_otp_secret(self, secret: str) -> str:
        return self.fernet.encrypt(secret.encode("utf-8")).decode("utf-8")

    def decrypt_otp_secret(self, encrypted_secret: str) -> str:
        return self.fernet.decrypt(encrypted_secret.encode("utf-8")).decode("utf-8")


encryption_service = EncryptionService()
