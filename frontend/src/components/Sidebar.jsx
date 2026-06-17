import "../styles/Sidebar.css";

export default function Sidebar({
  sessions,
  sidebarOpen,
  onNewChat,
  onSwitchSession,
  onToggleSidebar,
}) {
  return (
    <aside className={`sidebar ${sidebarOpen ? "open" : "closed"}`}>
      {/* ── Header ─────────────────────────────────────────────────────────── */}
      <div className="sidebar-header">
        <div className="sidebar-logo">
          <span className="logo-icon">🧭</span>
          {sidebarOpen && <span className="logo-text">PaperPilot</span>}
        </div>
        <button className="icon-btn" onClick={onToggleSidebar} title="Toggle Sidebar">
          {sidebarOpen ? "◀" : "▶"}
        </button>
      </div>

      {/* ── New Chat Button ─────────────────────────────────────────────────── */}
      <button className="new-chat-btn" onClick={onNewChat}>
        <span className="new-chat-icon">＋</span>
        {sidebarOpen && <span>New Chat</span>}
      </button>

      {/* ── Sessions List ───────────────────────────────────────────────────── */}
      {sidebarOpen && (
        <div className="sessions-list">
          {sessions.length === 0 ? (
            <div className="no-sessions">
              <p>No chats yet</p>
              <p>Start a new conversation!</p>
            </div>
          ) : (
            <>
              <div className="sessions-label">Recent</div>
              {sessions.map((session) => (
                <button
                  key={session.id}
                  className={`session-item ${session.active ? "active" : ""}`}
                  onClick={() => onSwitchSession(session)}
                >
                  <span className="session-icon">💬</span>
                  <div className="session-info">
                    <div className="session-title truncate">
                      {session.title}
                    </div>
                    <div className="session-preview truncate">
                      {session.preview}
                    </div>
                  </div>
                </button>
              ))}
            </>
          )}
        </div>
      )}

      {/* ── Footer ─────────────────────────────────────────────────────────── */}
      {sidebarOpen && (
        <div className="sidebar-footer">
          <div className="sidebar-footer-text">
            <span>📚</span>
            <span>15 DL Papers · 5 Guides</span>
          </div>
        </div>
      )}
    </aside>
  );
}