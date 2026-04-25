from datetime import datetime

import httpx

from database import get_database
from ml.fraud_model import fraud_model_service
from redis_client import get_redis
from socket_manager import emit_fraud_alert
from utils.crypto import sha256_hex


class FraudService:
    async def ip_reputation(self, ip: str) -> float:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(f"http://ip-api.com/json/{ip}?fields=proxy,hosting,status")
                data = response.json()
                if data.get("status") == "success" and (data.get("proxy") or data.get("hosting")):
                    return 0.1
        except Exception:
            pass
        return 0.9

    async def evaluate_attempt(self, user_id: str, ip: str, features_payload: dict) -> dict:
        db = get_database()
        ip_hash = sha256_hex(ip)
        ip_score = await self.ip_reputation(ip)

        features_payload["ip_reputation_score"] = ip_score
        features = fraud_model_service.build_features(features_payload)
        decision = fraud_model_service.score_attempt(features)

        event = {
            "user_id": user_id,
            "ip_hash": ip_hash,
            "event_type": "ANOMALY",
            "severity": decision.severity,
            "action_taken": decision.action,
            "details": {"score": decision.score},
            "created_at": datetime.utcnow(),
        }
        if decision.severity in {"high", "critical"}:
            await db.fraud_events.insert_one(event)
        if decision.severity == "critical":
            await emit_fraud_alert("critical", f"Critical fraud signal for user {user_id[:8]}...")

        return {
            "score": decision.score,
            "severity": decision.severity,
            "action": decision.action,
        }

    async def track_multi_account_ip(self, election_id: str, student_id: str, ip: str) -> bool:
        redis = get_redis()
        key = f"election:ip:{election_id}:{sha256_hex(ip)}"
        await redis.sadd(key, student_id)
        await redis.expire(key, 24 * 3600)
        count = await redis.scard(key)
        return count >= 2


fraud_service = FraudService()
