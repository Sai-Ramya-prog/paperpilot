import os
import shutil
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from chat.session_manager import (
    session_exists,
    set_user_upload,
    remove_user_upload,
    has_user_upload
)
from ingestion.ingestion_pipeline import ingest_user_upload
from retrieval.chromadb_client import delete_session_chunks

router = APIRouter(prefix="/upload", tags=["upload"])

# ── Temp upload directory ─────────────────────────────────────────────────────
UPLOAD_DIR = "./temp_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ── Allowed file types ────────────────────────────────────────────────────────
ALLOWED_EXTENSIONS = {".pdf"}
MAX_FILE_SIZE_MB = 20
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


# ── Routes ────────────────────────────────────────────────────────────────────

@router.post("/{session_id}")
async def upload_draft(
    session_id: str,
    file: UploadFile = File(...)
):
    """
    Uploads a user draft PDF for a session.

    - Validates file type and size
    - Saves temporarily to disk
    - Runs ingestion pipeline on it
    - Stores chunks in ChromaDB tagged with session_id
    - Marks session as having user upload

    POST /upload/{session_id}
    Content-Type: multipart/form-data
    file: <pdf file>
    """

    # Validate session
    if not session_exists(session_id):
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {session_id}"
        )

    # Validate file extension
    filename = file.filename
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Only PDF files are allowed. Got: {ext}"
        )

    # Read file content
    content = await file.read()

    # Validate file size
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Max size is {MAX_FILE_SIZE_MB}MB."
        )

    # Validate not empty
    if len(content) == 0:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    # ── Save to temp directory ────────────────────────────────────────────────
    safe_filename = f"{session_id}_{filename}"
    temp_path = os.path.join(UPLOAD_DIR, safe_filename)

    try:
        with open(temp_path, "wb") as f:
            f.write(content)
        print(f"  💾 Saved temp file: {temp_path}")

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save file: {e}"
        )

    # ── Clean up previous upload if exists ────────────────────────────────────
    if has_user_upload(session_id):
        print(f"  🗑️  Removing previous upload for session: {session_id}")
        delete_session_chunks(session_id)
        remove_user_upload(session_id)

    # ── Run ingestion pipeline ────────────────────────────────────────────────
    try:
        print(f"  🔄 Ingesting user upload: {filename}")
        embedded_chunks = ingest_user_upload(
            pdf_path=temp_path,
            session_id=session_id
        )

        if not embedded_chunks:
            raise HTTPException(
                status_code=422,
                detail="Could not extract text from PDF. Make sure it is not scanned or image-only."
            )

        # Store chunks in ChromaDB
        from retrieval.chromadb_client import store_chunks
        store_chunks(embedded_chunks)

        # Mark session as having upload
        set_user_upload(session_id, filename)

        print(f"  ✅ Upload ingested: {len(embedded_chunks)} chunks stored")

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process PDF: {e}"
        )

    finally:
        # Always clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
            print(f"  🗑️  Temp file removed: {temp_path}")

    return JSONResponse(
        status_code=200,
        content={
            "message"      : "Draft uploaded and processed successfully",
            "filename"     : filename,
            "chunks_stored": len(embedded_chunks),
            "session_id"   : session_id
        }
    )


@router.delete("/{session_id}")
async def remove_upload(session_id: str):
    """
    Removes user uploaded draft from session.
    Deletes chunks from ChromaDB.

    DELETE /upload/{session_id}
    """
    if not session_exists(session_id):
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {session_id}"
        )

    if not has_user_upload(session_id):
        raise HTTPException(
            status_code=400,
            detail="No upload found for this session."
        )

    # Delete chunks from ChromaDB
    delete_session_chunks(session_id)

    # Update session
    remove_user_upload(session_id)

    return JSONResponse(
        status_code=200,
        content={
            "message"   : "Draft removed successfully",
            "session_id": session_id
        }
    )


@router.get("/{session_id}")
async def get_upload_status(session_id: str):
    """
    Returns upload status for a session.

    GET /upload/{session_id}
    """
    if not session_exists(session_id):
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {session_id}"
        )

    from chat.session_manager import get_upload_filename
    filename = get_upload_filename(session_id)

    return {
        "session_id"     : session_id,
        "has_user_upload": has_user_upload(session_id),
        "filename"       : filename
    }