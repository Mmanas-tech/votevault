import structlog
import pyotp

from config import settings
from redis_client import get_redis
from services.encryption_service import encryption_service

logger = structlog.get_logger()


class OTPService:
    async def generate_and_send(
        self, student_id: str, email: str, encrypted_secret: str | None
    ) -> str | None:
        redis = get_redis()
        sends_key = f"otp:sends:{student_id}"
        sends = await redis.incr(sends_key)
        if sends == 1:
            await redis.expire(sends_key, 600)
        if sends > 3:
            raise ValueError("OTP send limit exceeded")

        generated_encrypted_secret: str | None = None
        if encrypted_secret:
            secret = encryption_service.decrypt_otp_secret(encrypted_secret)
        else:
            secret = pyotp.random_base32()
            generated_encrypted_secret = encryption_service.encrypt_otp_secret(secret)

        code = pyotp.TOTP(secret, interval=settings.otp_expire_seconds).now()
        await redis.setex(f"otp:code:{student_id}", settings.otp_expire_seconds, code)

        # Attempt to send via SMTP; log code to console in dev if SMTP is not configured
        await self._send_email(email, code)

        return generated_encrypted_secret

    async def _send_email(self, email: str, code: str) -> None:
        if not settings.smtp_password or settings.smtp_password in ("your-app-password", ""):
            logger.warning(
                "otp_dev_mode",
                msg=f"SMTP not configured. OTP for {email}: {code}",
                otp=code,
                email=email,
            )
            return

        try:
            from email.message import EmailMessage

            import aiosmtplib

            msg = EmailMessage()
            msg["From"] = settings.smtp_user
            msg["To"] = email
            msg["Subject"] = "VoteVault OTP Verification"
            msg.set_content(
                f"Your VoteVault OTP is: {code}\n\n"
                f"It expires in {settings.otp_expire_seconds // 60} minutes.\n"
                f"Do not share this code with anyone."
            )

            await aiosmtplib.send(
                msg,
                hostname=settings.smtp_host,
                port=settings.smtp_port,
                username=settings.smtp_user,
                password=settings.smtp_password,
                start_tls=True,
            )
            logger.info("otp_email_sent", email=email)
        except Exception as exc:
            logger.error("otp_email_failed", error=str(exc), email=email)

    async def verify(self, student_id: str, otp_code: str) -> bool:
        redis = get_redis()
        lock_key = f"otp:lock:{student_id}"
        if await redis.exists(lock_key):
            return False

        expected = await redis.get(f"otp:code:{student_id}")
        if expected and expected == otp_code:
            await redis.delete(f"otp:code:{student_id}")
            await redis.delete(f"otp:fails:{student_id}")
            return True

        fails = await redis.incr(f"otp:fails:{student_id}")
        await redis.expire(f"otp:fails:{student_id}", 600)
        if fails >= 5:
            await redis.setex(lock_key, 1800, "1")
        return False


otp_service = OTPService()
