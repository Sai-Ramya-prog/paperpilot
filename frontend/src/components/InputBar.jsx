import { useState, useRef, useEffect } from "react";
import "../styles/InputBar.css";

export default function InputBar({ onSendMessage, isLoading }) {
  const [input, setInput] = useState("");
  const textareaRef = useRef(null);

  // ── Auto resize textarea ───────────────────────────────────────────────────
  useEffect(() => {
    const textarea = textareaRef.current;
    if (!textarea) return;
    textarea.style.height = "auto";
    textarea.style.height = Math.min(textarea.scrollHeight, 160) + "px";
  }, [input]);

  // ── Send on Enter (Shift+Enter for newline) ────────────────────────────────
  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // ── Send Message ───────────────────────────────────────────────────────────
  const handleSend = () => {
    const trimmed = input.trim();
    if (!trimmed || isLoading) return;
    onSendMessage(trimmed);
    setInput("");

    // Reset textarea height
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }
  };

  // ── Render ─────────────────────────────────────────────────────────────────
  return (
    <div className="inputbar">
      <div className={`inputbar-inner ${isLoading ? "loading" : ""}`}>
        {/* Textarea */}
        <textarea
          ref={textareaRef}
          className="inputbar-textarea"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask about research structure, methodology, results..."
          disabled={isLoading}
          rows={1}
        />

        {/* Send Button */}
        <button
          className={`send-btn ${input.trim() && !isLoading ? "active" : ""}`}
          onClick={handleSend}
          disabled={!input.trim() || isLoading}
          title="Send message"
        >
          {isLoading ? (
            <span className="send-spinner" />
          ) : (
            <span className="send-icon">↑</span>
          )}
        </button>
      </div>

      {/* Hint */}
      <div className="inputbar-hint">
        Press <kbd>Enter</kbd> to send · <kbd>Shift + Enter</kbd> for new line
      </div>
    </div>
  );
}