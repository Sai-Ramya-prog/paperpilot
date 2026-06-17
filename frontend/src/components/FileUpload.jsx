import { useRef, useState } from "react";
import { uploadDraft, removeDraft } from "../services/api";
import "../styles/FileUpload.css";

export default function FileUpload({
  sessionId,
  uploadedFile,
  onFileUpload,
  onFileRemove,
}) {
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError]             = useState(null);
  const fileInputRef                  = useRef(null);

  // ── Trigger file input ─────────────────────────────────────────────────────
  const handleClick = () => {
    if (!sessionId) {
      setError("Please send a message first to start a session.");
      setTimeout(() => setError(null), 3000);
      return;
    }
    fileInputRef.current?.click();
  };

  // ── Handle file selected ───────────────────────────────────────────────────
  const handleFileChange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    // Validate type
    if (!file.name.endsWith(".pdf")) {
      setError("Only PDF files are allowed.");
      setTimeout(() => setError(null), 3000);
      return;
    }

    // Validate size (20MB)
    if (file.size > 20 * 1024 * 1024) {
      setError("File too large. Max size is 20MB.");
      setTimeout(() => setError(null), 3000);
      return;
    }

    setIsUploading(true);
    setError(null);

    try {
      await uploadDraft(sessionId, file);
      onFileUpload(file.name);
    } catch (err) {
      const msg =
        err.response?.data?.detail || "Upload failed. Please try again.";
      setError(msg);
      setTimeout(() => setError(null), 4000);
    } finally {
      setIsUploading(false);
      // Reset input so same file can be re-uploaded
      e.target.value = "";
    }
  };

  // ── Handle remove ──────────────────────────────────────────────────────────
  const handleRemove = async () => {
    if (!sessionId) return;
    try {
      await removeDraft(sessionId);
      onFileRemove();
    } catch (err) {
      console.error("Failed to remove draft:", err);
    }
  };

  // ── Render ─────────────────────────────────────────────────────────────────
  return (
    <div className="file-upload">
      {/* Hidden file input */}
      <input
        ref={fileInputRef}
        type="file"
        accept=".pdf"
        onChange={handleFileChange}
        style={{ display: "none" }}
      />

      {/* Upload Button */}
      <button
        className={`upload-btn ${isUploading ? "uploading" : ""} ${uploadedFile ? "has-file" : ""}`}
        onClick={uploadedFile ? handleRemove : handleClick}
        disabled={isUploading}
        title={uploadedFile ? "Remove draft" : "Upload your draft PDF"}
      >
        {isUploading ? (
          <>
            <span className="upload-spinner" />
            <span>Uploading...</span>
          </>
        ) : uploadedFile ? (
          <>
            <span>📄</span>
            <span>Draft uploaded</span>
            <span className="upload-remove">✕</span>
          </>
        ) : (
          <>
            <span>📎</span>
            <span>Upload draft</span>
          </>
        )}
      </button>

      {/* Error message */}
      {error && (
        <div className="upload-error">
          ⚠️ {error}
        </div>
      )}
    </div>
  );
}