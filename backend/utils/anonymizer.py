from utils.crypto import hmac_sha256


def anonymous_vote_id(user_id: str, election_id: str, salt: str) -> str:
    return hmac_sha256(salt, f"{user_id}:{election_id}")
