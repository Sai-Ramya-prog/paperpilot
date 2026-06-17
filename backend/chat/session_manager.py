import uuid
from typing import Dict, List, Optional
from datetime import datetime


# ── In-memory session store ───────────────────────────────────────────────────
# Structure:
# {
#     "session_id": {
#         "created_at"     : "2024-01-01 12:00:00",
#         "last_active"    : "2024-01-01 12:05:00",
#         "history"        : [...],
#         "has_user_upload": False,
#         "upload_filename": None
#     }
# }

sessions: Dict[str, Dict] = {}


# ── Session Creation ──────────────────────────────────────────────────────────

def create_session() -> str:
    """
    Creates a new session and returns session_id.
    Called when user opens PaperPilot for first time.
    """
    session_id = str(uuid.uuid4())

    sessions[session_id] = {
        "created_at"     : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "last_active"    : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "history"        : [],
        "has_user_upload": False,
        "upload_filename": None
    }

    print(f"  ✅ Session created: {session_id}")
    return session_id


# ── Session Validation ────────────────────────────────────────────────────────

def session_exists(session_id: str) -> bool:
    """
    Checks if session exists.
    """
    return session_id in sessions


def get_session(session_id: str) -> Optional[Dict]:
    """
    Returns session data or None if not found.
    """
    return sessions.get(session_id, None)


# ── History Management ────────────────────────────────────────────────────────

def get_history(session_id: str) -> List[Dict]:
    """
    Returns chat history for a session.
    Returns empty list if session not found.
    """
    session = get_session(session_id)
    if not session:
        return []
    return session["history"]


def add_message(
    session_id: str,
    role: str,
    content: str
) -> None:
    """
    Adds a message to session history.

    Args:
        session_id : session identifier
        role       : "user" or "assistant"
        content    : message text
    """
    if not session_exists(session_id):
        print(f"  ⚠️  Session not found: {session_id}")
        return

    sessions[session_id]["history"].append({
        "role"      : role,
        "content"   : content,
        "timestamp" : datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

    # Update last active
    sessions[session_id]["last_active"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def clear_history(session_id: str) -> None:
    """
    Clears chat history for a session.
    Keeps session alive but resets conversation.
    """
    if not session_exists(session_id):
        return

    sessions[session_id]["history"] = []
    print(f"  🗑️  History cleared: {session_id}")


# ── Upload Management ─────────────────────────────────────────────────────────

def set_user_upload(
    session_id: str,
    filename: str
) -> None:
    """
    Marks session as having a user uploaded draft.
    Called after successful PDF upload and ingestion.
    """
    if not session_exists(session_id):
        return

    sessions[session_id]["has_user_upload"] = True
    sessions[session_id]["upload_filename"]  = filename
    print(f"  📤 Upload registered for session: {session_id} → {filename}")


def remove_user_upload(session_id: str) -> None:
    """
    Removes user upload flag from session.
    Called when user uploads a new draft
    (old one gets replaced).
    """
    if not session_exists(session_id):
        return

    sessions[session_id]["has_user_upload"] = False
    sessions[session_id]["upload_filename"]  = None


def has_user_upload(session_id: str) -> bool:
    """
    Returns True if session has an uploaded draft.
    """
    session = get_session(session_id)
    if not session:
        return False
    return session["has_user_upload"]


def get_upload_filename(session_id: str) -> Optional[str]:
    """
    Returns uploaded filename for a session.
    """
    session = get_session(session_id)
    if not session:
        return None
    return session["upload_filename"]


# ── Session Deletion ──────────────────────────────────────────────────────────

def delete_session(session_id: str) -> None:
    """
    Deletes a session completely.
    Called when user explicitly ends session.
    """
    if session_id in sessions:
        del sessions[session_id]
        print(f"  🗑️  Session deleted: {session_id}")


# ── Session Stats ─────────────────────────────────────────────────────────────

def get_session_stats(session_id: str) -> Optional[Dict]:
    """
    Returns stats for a session.
    Useful for frontend to display session info.
    """
    session = get_session(session_id)
    if not session:
        return None

    return {
        "session_id"     : session_id,
        "created_at"     : session["created_at"],
        "last_active"    : session["last_active"],
        "message_count"  : len(session["history"]),
        "has_user_upload": session["has_user_upload"],
        "upload_filename": session["upload_filename"]
    }


def get_all_sessions() -> List[Dict]:
    """
    Returns stats for all active sessions.
    Useful for debugging.
    """
    return [get_session_stats(sid) for sid in sessions]