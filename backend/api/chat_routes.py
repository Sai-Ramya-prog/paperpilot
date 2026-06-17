from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from chat.chat_handler import handle_chat, generate_session_title
from chat.session_manager import (
    create_session,
    session_exists,
    get_history,
    clear_history,
    delete_session,
    get_session_stats
)

router = APIRouter(prefix="/chat", tags=["chat"])


# ── Request / Response Models ─────────────────────────────────────────────────

class ChatRequest(BaseModel):
    query      : str
    session_id : Optional[str] = None


class ChatResponse(BaseModel):
    response   : str
    sources    : list
    session_id : str
    title      : Optional[str] = None


class SessionResponse(BaseModel):
    session_id : str
    created_at : str
    last_active: str
    message_count   : int
    has_user_upload : bool
    upload_filename : Optional[str] = None


# ── Routes ────────────────────────────────────────────────────────────────────

@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint.

    - If session_id not provided → creates new session
    - Runs full RAG pipeline
    - Returns response + sources + session_id

    POST /chat/
    {
        "query"      : "How do I write a methodology section?",
        "session_id" : "abc-123"   ← optional
    }
    """
    # Create session if not provided
    if not request.session_id:
        session_id = create_session()
        is_first_message = True
    else:
        session_id = request.session_id
        if not session_exists(session_id):
            raise HTTPException(
                status_code=404,
                detail=f"Session not found: {session_id}"
            )
        history = get_history(session_id)
        is_first_message = len(history) == 0

    # Validate query
    query = request.query.strip()
    if not query:
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty"
        )

    if len(query) > 2000:
        raise HTTPException(
            status_code=400,
            detail="Query too long. Max 2000 characters."
        )

    try:
        # Run RAG pipeline
        result = await handle_chat(
            query=query,
            session_id=session_id
        )

        # Generate title for first message
        title = None
        if is_first_message:
            title = await generate_session_title(query)

        return ChatResponse(
            response   = result["response"],
            sources    = result["sources"],
            session_id = session_id,
            title      = title
        )

    except RuntimeError as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.get("/session/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str):
    """
    Returns session stats.

    GET /chat/session/{session_id}
    """
    if not session_exists(session_id):
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {session_id}"
        )

    stats = get_session_stats(session_id)
    return SessionResponse(**stats)


@router.get("/history/{session_id}")
async def get_chat_history(session_id: str):
    """
    Returns full chat history for a session.

    GET /chat/history/{session_id}
    """
    if not session_exists(session_id):
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {session_id}"
        )

    history = get_history(session_id)

    return {
        "session_id"   : session_id,
        "message_count": len(history),
        "history"      : history
    }


@router.delete("/history/{session_id}")
async def clear_chat_history(session_id: str):
    """
    Clears chat history but keeps session alive.

    DELETE /chat/history/{session_id}
    """
    if not session_exists(session_id):
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {session_id}"
        )

    clear_history(session_id)

    return {
        "message"   : "Chat history cleared",
        "session_id": session_id
    }


@router.delete("/session/{session_id}")
async def end_session(session_id: str):
    """
    Ends and deletes a session completely.
    Also cleans up any user uploaded chunks from ChromaDB.

    DELETE /chat/session/{session_id}
    """
    if not session_exists(session_id):
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {session_id}"
        )

    # Clean up user upload chunks from ChromaDB
    from retrieval.chromadb_client import delete_session_chunks
    delete_session_chunks(session_id)

    # Delete session
    delete_session(session_id)

    return {
        "message"   : "Session ended successfully",
        "session_id": session_id
    }