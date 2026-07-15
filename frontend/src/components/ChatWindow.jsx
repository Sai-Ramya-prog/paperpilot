import { useEffect, useRef } from "react";
import MessageBubble from "./MessageBubble";
import InputBar from "./InputBar";
import FileUpload from "./FileUpload";
import "../styles/ChatWindow.css";

export default function ChatWindow({
  messages,
  isLoading,
  sessionId,
  uploadedFile,
  sidebarOpen,
  onSendMessage,
  onFileUpload,
  onFileRemove,
  onClearChat,
  onToggleSidebar,
}) {
  const bottomRef = useRef(null);

  // ── Auto scroll to bottom on new message ──────────────────────────────────
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  // ── Render ─────────────────────────────────────────────────────────────────
  return (
    <main className="chat-window">
      {/* ── Top Bar ──────────────────────────────────────────────────────── */}
      <div className="chat-topbar">
        <div className="topbar-left">
          {!sidebarOpen && (
            <button className="icon-btn" onClick={onToggleSidebar} title="Open Sidebar">
              ▶
            </button>
          )}
          <span className="topbar-title">PaperPilot</span>
          <span className="topbar-subtitle">DL Research Assistant</span>
        </div>

        <div className="topbar-right">
          {/* Uploaded file indicator */}
          {uploadedFile && (
            <div className="upload-indicator">
              <span>📄</span>
              <span className="upload-filename truncate">{uploadedFile}</span>
              <button
                className="remove-upload-btn"
                onClick={onFileRemove}
                title="Remove draft"
              >
                ✕
              </button>
            </div>
          )}

          {/* Clear chat button */}
          {messages.length > 0 && (
            <button
              className="clear-btn"
              onClick={onClearChat}
              title="Clear chat"
            >
              🗑 Clear
            </button>
          )}
        </div>
      </div>

      {/* ── Messages Area ────────────────────────────────────────────────── */}
      <div className="messages-area">
        {messages.length === 0 ? (
          /* Welcome Screen */
          <div className="welcome-screen">
            <div className="welcome-icon">🧭</div>
            <h1 className="welcome-title">Welcome to PaperPilot</h1>
            <p className="welcome-subtitle">
              Your AI guide to deep learning research
            </p>

            <div className="suggestions-grid">
              {SUGGESTIONS.map((s, i) => (
                <button
                  key={i}
                  className="suggestion-card"
                  onClick={() => onSendMessage(s.text)}
                >
                  <span className="suggestion-icon">{s.icon}</span>
                  <span className="suggestion-text">{s.text}</span>
                </button>
              ))}
            </div>
          </div>
        ) : (
          /* Messages */
          <>
            {messages.map((msg, index) => (
              <MessageBubble key={index} message={msg} />
            ))}

            {/* Loading indicator */}
            {isLoading && (
              <div className="loading-bubble">
                <div className="loading-dots">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            )}

            <div ref={bottomRef} />
          </>
        )}
      </div>

      {/* ── Input Area ───────────────────────────────────────────────────── */}
      <div className="input-area">
        <FileUpload
          sessionId={sessionId}
          uploadedFile={uploadedFile}
          onFileUpload={onFileUpload}
          onFileRemove={onFileRemove}
        />
        <InputBar
          onSendMessage={onSendMessage}
          isLoading={isLoading}
        />
      </div>
    </main>
  );
}

// ── Suggestion Cards ──────────────────────────────────────────────────────────
const SUGGESTIONS = [
  {
    icon: "📝",
    text: "How should I structure my deep learning research paper?",
  },
  {
    icon: "🔬",
    text: "How do I write a strong methodology section?",
  },
  {
    icon: "📊",
    text: "How should I present my experimental results?",
  },
  {
    icon: "✅",
    text: "What makes a deep learning paper get accepted?",
  },
  {
    icon: "📖",
    text: "How do I write a good related work section?",
  },
  {
    icon: "🎯",
    text: "How did the Attention Is All You Need paper present its contributions?",
  },
];