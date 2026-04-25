import socketio

sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*")
socket_app = socketio.ASGIApp(sio)


@sio.event
async def connect(sid, environ, auth):
    return True


@sio.on("join_election")
async def join_election(sid, data):
    election_id = data.get("election_id")
    if election_id:
        await sio.enter_room(sid, f"election:{election_id}")


@sio.on("upvote_question")
async def upvote_question(sid, data):
    await sio.emit("qa_new_question", data)


async def emit_vote_update(election_id: str, total_votes: int, turnout_pct: float, candidates_pct: list[dict]) -> None:
    await sio.emit(
        "vote_update",
        {
            "election_id": election_id,
            "total_votes": total_votes,
            "turnout_pct": turnout_pct,
            "candidates_pct": candidates_pct,
        },
        room=f"election:{election_id}",
    )


async def emit_election_started(election_id: str, title: str, end_time: str) -> None:
    await sio.emit("election_started", {"election_id": election_id, "title": title, "end_time": end_time})


async def emit_election_closed(election_id: str, title: str) -> None:
    await sio.emit("election_closed", {"election_id": election_id, "title": title})


async def emit_fraud_alert(severity: str, message: str) -> None:
    await sio.emit("fraud_alert", {"severity": severity, "message": message}, room="admins")
