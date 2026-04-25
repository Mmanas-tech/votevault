import asyncio
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext

MONGO_URI = "mongodb://localhost:27017/votevault"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)


async def main() -> None:
    client = AsyncIOMotorClient(MONGO_URI)
    db = client.get_default_database(default="votevault")

    await db.users.delete_many({})
    await db.elections.delete_many({})
    await db.candidates.delete_many({})
    await db.votes.delete_many({})
    await db.audit_logs.delete_many({})
    await db.fraud_events.delete_many({})

    election_id = str(uuid4())
    now = datetime.now(timezone.utc)

    election = {
        "_id": election_id,
        "title": "Greenfield University Student Council Elections 2025",
        "description": "Annual leadership elections for student governance.",
        "institution": "Greenfield University",
        "positions": ["President", "Vice President", "Secretary"],
        "start_time": now - timedelta(hours=2),
        "end_time": now + timedelta(days=2),
        "status": "active",
        "blockchain_contract_address": "0x0000000000000000000000000000000000000000",
        "eligible_departments": [],
        "total_registered": 50,
        "created_by": "admin-1",
        "created_at": now,
        "election_public_key": "",
    }
    await db.elections.insert_one(election)

    candidate_names = ["Kai Morgan", "Nora Patel", "Leo Alvarez", "Iris Zhang", "Ethan Brooks"]
    colors = ["#6C63FF", "#00D4AA", "#FF6B35", "#E040FB", "#29B6F6"]

    for i, name in enumerate(candidate_names):
        await db.candidates.insert_one(
            {
                "_id": str(uuid4()),
                "election_id": election_id,
                "user_id": str(uuid4()),
                "position": "President" if i == 0 else "Vice President" if i == 1 else "Secretary",
                "full_name": name,
                "photo_url": f"https://picsum.photos/seed/{i}/600/700",
                "manifesto": "Sustainable campus growth, transparent budgeting, and better student services.",
                "manifesto_score": round(4.1 + i * 0.12, 2),
                "achievements": [
                    {"year": 2023, "title": "Academic Leadership Award", "institution": "Greenfield University", "icon": "award"},
                    {"year": 2024, "title": "Community Outreach Lead", "institution": "Campus Senate", "icon": "users"},
                ],
                "frame_start": i * 24 + 1,
                "frame_end": min((i + 1) * 24, 120),
                "accent_color": colors[i],
                "vote_count": 0,
                "created_at": now,
            }
        )

    for i in range(50):
        await db.users.insert_one(
            {
                "_id": str(uuid4()),
                "student_id": f"GFU-25-{i+1:04d}",
                "email": f"voter{i+1}@greenfield.edu",
                "phone": f"+1555000{i+1:04d}",
                "full_name": f"Voter {i+1}",
                "department": ["Engineering", "Business", "Arts", "Science"][i % 4],
                "year": (i % 5) + 1,
                "role": "voter",
                "password_hash": pwd_context.hash("Password@123"),
                "otp_secret": None,
                "face_embedding": None,
                "has_voted": {},
                "is_eligible": False,
                "is_blocked": False,
                "failed_attempts": 0,
                "last_attempt_at": None,
                "created_at": now,
            }
        )

    for i in range(3):
        await db.users.insert_one(
            {
                "_id": f"admin-{i+1}",
                "student_id": f"ADM-25-{i+1:03d}",
                "email": f"admin{i+1}@greenfield.edu",
                "phone": f"+1555111{i+1:04d}",
                "full_name": f"Admin {i+1}",
                "department": "Administration",
                "year": 5,
                "role": "admin",
                "password_hash": pwd_context.hash("AdminPass@123"),
                "otp_secret": None,
                "face_embedding": None,
                "has_voted": {},
                "is_eligible": True,
                "is_blocked": False,
                "failed_attempts": 0,
                "last_attempt_at": None,
                "created_at": now,
            }
        )

    print("Seed complete")
    client.close()


if __name__ == "__main__":
    asyncio.run(main())
