from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

    app_env: str = Field(default="development", alias="APP_ENV")
    app_name: str = "VoteVault API"
    api_prefix: str = "/api/v1"
    frontend_origin: str = "http://localhost:3000"

    secret_key: str = Field(default="votevault-dev-secret", alias="SECRET_KEY")
    fernet_secret_key: str = Field(default="", alias="FERNET_SECRET_KEY")

    mongo_uri: str = Field(default="mongodb://localhost:27017/votevault", alias="MONGO_URI")
    mongo_db_name: str = "votevault"

    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")

    jwt_algorithm: str = Field(default="RS256", alias="JWT_ALGORITHM")
    jwt_private_key_path: str = Field(default="./keys/private.pem", alias="JWT_PRIVATE_KEY_PATH")
    jwt_public_key_path: str = Field(default="./keys/public.pem", alias="JWT_PUBLIC_KEY_PATH")
    access_token_expire_minutes: int = Field(default=15, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(default=7, alias="REFRESH_TOKEN_EXPIRE_DAYS")

    smtp_host: str = Field(default="smtp.gmail.com", alias="SMTP_HOST")
    smtp_port: int = Field(default=587, alias="SMTP_PORT")
    smtp_user: str = Field(default="noreply@votevault.dev", alias="SMTP_USER")
    smtp_password: str = Field(default="", alias="SMTP_PASSWORD")
    otp_expire_seconds: int = Field(default=300, alias="OTP_EXPIRE_SECONDS")

    web3_provider_url: str = Field(default="http://localhost:8545", alias="WEB3_PROVIDER_URL")
    contract_address: str = Field(default="0x0000000000000000000000000000000000000000", alias="CONTRACT_ADDRESS")
    admin_wallet_address: str = Field(default="0x0000000000000000000000000000000000000000", alias="ADMIN_WALLET_ADDRESS")
    admin_wallet_private_key: str = Field(
        default="0x0000000000000000000000000000000000000000000000000000000000000001",
        alias="ADMIN_WALLET_PRIVATE_KEY",
    )
    chain_id: int = Field(default=1337, alias="CHAIN_ID")

    vite_api_base_url: str = Field(default="http://localhost:8000/api/v1", alias="VITE_API_BASE_URL")
    vite_socket_url: str = Field(default="http://localhost:8000", alias="VITE_SOCKET_URL")
    vite_total_frame_count: int = Field(default=120, alias="VITE_TOTAL_FRAME_COUNT")

    deepface_home: str = Field(default="./ml/models", alias="DEEPFACE_HOME")

    @property
    def jwt_private_key(self) -> str:
        p = Path(self.jwt_private_key_path)
        if p.exists():
            return p.read_text(encoding="utf-8")
        raise FileNotFoundError(f"JWT private key not found at {p.resolve()}")

    @property
    def jwt_public_key(self) -> str:
        p = Path(self.jwt_public_key_path)
        if p.exists():
            return p.read_text(encoding="utf-8")
        raise FileNotFoundError(f"JWT public key not found at {p.resolve()}")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
