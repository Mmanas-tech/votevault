from collections import Counter

from database import get_database


class ResultService:
    async def live_percentages(self, election_id: str) -> list[dict]:
        db = get_database()
        candidates = await db.candidates.find({"election_id": election_id}).to_list(None)
        total_votes = await db.votes.count_documents({"election_id": election_id})

        if total_votes == 0:
            return [{"id": c["_id"], "name": c["full_name"], "percentage": 0.0} for c in candidates]

        counts = Counter()
        votes = await db.votes.find({"election_id": election_id}).to_list(None)
        for vote in votes:
            counts[vote["candidate_id"]] += 1

        return [
            {
                "id": c["_id"],
                "name": c["full_name"],
                "percentage": round((counts[c["_id"]] / total_votes) * 100, 2),
            }
            for c in candidates
        ]


result_service = ResultService()
