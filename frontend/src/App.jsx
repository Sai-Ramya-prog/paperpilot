import { useState, useEffect } from "react";
import Sidebar from "./components/Sidebar.jsx";
import ChatWindow from "./components/ChatWindow.jsx";
import { sendMessage, clearHistory, endSession } from "./services/api";

export default function App() {
  // ── State ──────────────────────────────────────────────────────────────────
  const [sessionId, setSessionId]       = useState(null);
  const [messages, setMessages]         = useState([]);
  const [sessions, setSessions]         = useState([]);
  const [isLoading, setIsLoading]       = useState(false);
  const [uploadedFile, setUploadedFile] = useState(null);
  const [sidebarOpen, setSidebarOpen]   = useState(true);

  // ── Send Message ───────────────────────────────────────────────────────────
  const handleSendMessage = async (query) => {
    if (!query.trim() || isLoading) return;

    // Add user message immediately
    const userMessage = {
      role     : "user",
      content  : query,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const result = await sendMessage(query, sessionId);

      // Set session id from first response
      if (!sessionId) {
        setSessionId(result.session_id);

        // Add to sessions list with generated title
        setSessions((prev) => [
          {
            id      : result.session_id,
            title   : result.title || "New Research Chat",
            preview : query.slice(0, 60),
            active  : true,
          },
          ...prev.map((s) => ({ ...s, active: false })),
        ]);
      }

      // Add assistant response
      const assistantMessage = {
        role     : "assistant",
        content  : result.response,
        sources  : result.sources || [],
        timestamp: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, assistantMessage]);

    } catch (error) {
      // Add error message
      setMessages((prev) => [
        ...prev,
        {
          role     : "assistant",
          content  : "Sorry, something went wrong. Please try again.",
          sources  : [],
          timestamp: new Date().toISOString(),
          isError  : true,
        },
      ]);
      console.error("Chat error:", error);
    } finally {
      setIsLoading(false);
    }
  };

  // ── New Chat ───────────────────────────────────────────────────────────────
  const handleNewChat = async () => {
    // End current session
    if (sessionId) {
      try {
        await endSession(sessionId);
      } catch (e) {
        console.error("Failed to end session:", e);
      }
    }

    // Reset state
    setSessionId(null);
    setMessages([]);
    setUploadedFile(null);
  };

  // ── Switch Session ─────────────────────────────────────────────────────────
  const handleSwitchSession = (session) => {
    // Mark active session
    setSessions((prev) =>
      prev.map((s) => ({ ...s, active: s.id === session.id }))
    );
    setSessionId(session.id);
    setMessages([]);
    setUploadedFile(null);
  };

  // ── Clear Chat ─────────────────────────────────────────────────────────────
  const handleClearChat = async () => {
    if (!sessionId) return;
    try {
      await clearHistory(sessionId);
      setMessages([]);
    } catch (e) {
      console.error("Failed to clear history:", e);
    }
  };

  // ── Upload Handler ─────────────────────────────────────────────────────────
  const handleFileUpload = (filename) => {
    setUploadedFile(filename);

    // Add system message to chat
    setMessages((prev) => [
      ...prev,
      {
        role     : "system",
        content  : `📄 "${filename}" uploaded successfully. You can now ask questions about your draft!`,
        timestamp: new Date().toISOString(),
      },
    ]);
  };

  const handleFileRemove = () => {
    setUploadedFile(null);

    setMessages((prev) => [
      ...prev,
      {
        role     : "system",
        content  : "Draft removed. Answers will now use only the knowledge base.",
        timestamp: new Date().toISOString(),
      },
    ]);
  };

  // ── Render ─────────────────────────────────────────────────────────────────
  return (
    <div className="app-layout">
      {/* Sidebar */}
      <Sidebar
        sessions={sessions}
        sidebarOpen={sidebarOpen}
        onNewChat={handleNewChat}
        onSwitchSession={handleSwitchSession}
        onToggleSidebar={() => setSidebarOpen((prev) => !prev)}
      />

      {/* Main Chat */}
      <ChatWindow
        messages={messages}
        isLoading={isLoading}
        sessionId={sessionId}
        uploadedFile={uploadedFile}
        sidebarOpen={sidebarOpen}
        onSendMessage={handleSendMessage}
        onFileUpload={handleFileUpload}
        onFileRemove={handleFileRemove}
        onClearChat={handleClearChat}
        onToggleSidebar={() => setSidebarOpen((prev) => !prev)}
      />
    </div>
  );
}