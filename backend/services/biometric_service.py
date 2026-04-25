from ml.face_model import face_verification_service
from services.encryption_service import encryption_service


class BiometricService:
    def register_embedding(self, image_base64: str) -> str:
        embedding = face_verification_service.get_embedding(image_base64)
        return encryption_service.encrypt_embedding(embedding)

    def verify_embedding(self, stored_encrypted_embedding: str, image_base64: str) -> tuple[bool, float]:
        stored = encryption_service.decrypt_embedding(stored_encrypted_embedding)
        live = face_verification_service.get_embedding(image_base64)
        return face_verification_service.verify(stored, live)


biometric_service = BiometricService()
