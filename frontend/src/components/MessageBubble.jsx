import { useState } from "react";
import "../styles/MessageBubble.css";

export default function MessageBubble({ message }) {
  const [sourcesOpen, setSourcesOpen] = useState(false);

  const isUser      = message.role === "user";
  const isSystem    = message.role === "system";
  const isAssistant = message.role === "assistant";
  const hasSources  = message.sources && message.sources.length > 0;

  // ── System Message ─────────────────────────────────────────────────────────
  if (isSystem) {
    return (
      <div className="system-message">
        <span>{message.content}</span>
      </div>
    );
  }

  // ── User / Assistant Message ───────────────────────────────────────────────
  return (
    <div className={`message-row ${isUser ? "user-row" : "assistant-row"}`}>
      <div className="message-wrapper">
        {/* Avatar */}
        <div className={`avatar ${isUser ? "user-avatar" : "assistant-avatar"}`}>
          {isUser ? "U" : "🧭"}
        </div>

        {/* Bubble */}
        <div className="bubble-container">
          <div className={`bubble ${isUser ? "user-bubble" : "assistant-bubble"}`}>
            {isUser ? (
              // User message — plain text
              <p className="user-text">{message.content}</p>
            ) : (
              // Assistant message — rendered markdown
              <div
                className="markdown assistant-text"
                dangerouslySetInnerHTML={{
                  __html: renderMarkdown(message.content),
                }}
              />
            )}

            {/* Error indicator */}
            {message.isError && (
              <div className="error-indicator">
                ⚠️ Something went wrong
              </div>
            )}
          </div>

          {/* Sources toggle */}
          {isAssistant && hasSources && (
            <div className="sources-section">
              <button
                className="sources-toggle"
                onClick={() => setSourcesOpen((prev) => !prev)}
              >
                <span className="sources-icon">📚</span>
                <span>
                  {sourcesOpen ? "Hide" : "Show"} sources ({message.sources.length})
                </span>
                <span className={`chevron ${sourcesOpen ? "open" : ""}`}>›</span>
              </button>

              {sourcesOpen && (
                <div className="sources-list">
                  {message.sources.map((source, i) => (
                    <div key={i} className="source-card">
                      <div className="source-header">
                        <span className="source-badge">
                          {source.source === "user_upload" ? "📝 Your Draft" : "📚 Knowledge Base"}
                        </span>
                        <span className="source-score">
                          {Math.round(source.score * 100)}% match
                        </span>
                      </div>
                      <div className="source-paper">{source.paper}</div>
                      <div className="source-meta">
                        <span className="source-tag">{source.section}</span>
                        {source.subsection && source.subsection !== "none" && (
                          <span className="source-tag">{source.subsection}</span>
                        )}
                        <span className="source-tag">Page {source.page}</span>
                        <span className="source-tag">{source.year}</span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Timestamp */}
          <div className="message-timestamp">
            {formatTime(message.timestamp)}
          </div>
        </div>
      </div>
    </div>
  );
}

// ── Simple Markdown Renderer ──────────────────────────────────────────────────
function renderMarkdown(text) {
  if (!text) return "";

  return text
    // Code blocks
    .replace(/```(\w+)?\n([\s\S]*?)```/g, "<pre><code>$2</code></pre>")
    // Inline code
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    // Bold
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    // Italic
    .replace(/\*(.+?)\*/g, "<em>$1</em>")
    // Headers
    .replace(/^### (.+)$/gm, "<h3>$1</h3>")
    .replace(/^## (.+)$/gm, "<h2>$1</h2>")
    .replace(/^# (.+)$/gm, "<h1>$1</h1>")
    // Bullet points
    .replace(/^[-*] (.+)$/gm, "<li>$1</li>")
    .replace(/(<li>.*<\/li>)/gs, "<ul>$1</ul>")
    // Numbered lists
    .replace(/^\d+\. (.+)$/gm, "<li>$1</li>")
    // Horizontal rule
    .replace(/^---$/gm, "<hr>")
    // Line breaks
    .replace(/\n\n/g, "</p><p>")
    .replace(/\n/g, "<br>")
    // Wrap in paragraph
    .replace(/^(?!<)(.+)/, "<p>$1</p>");
}

// ── Time Formatter ────────────────────────────────────────────────────────────
function formatTime(timestamp) {
  if (!timestamp) return "";
  const date = new Date(timestamp);
  return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}