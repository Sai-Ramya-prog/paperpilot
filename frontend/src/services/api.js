import axios from "axios";

const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// ── Chat ──────────────────────────────────────────────────────────────────────

export const sendMessage = async (query, sessionId) => {
  const response = await api.post("/chat/", {
    query,
    session_id: sessionId || null,
  });
  return response.data;
};

export const getChatHistory = async (sessionId) => {
  const response = await api.get(`/chat/history/${sessionId}`);
  return response.data;
};

export const clearHistory = async (sessionId) => {
  const response = await api.delete(`/chat/history/${sessionId}`);
  return response.data;
};

export const endSession = async (sessionId) => {
  const response = await api.delete(`/chat/session/${sessionId}`);
  return response.data;
};

export const getSessionStats = async (sessionId) => {
  const response = await api.get(`/chat/session/${sessionId}`);
  return response.data;
};

// ── Upload ────────────────────────────────────────────────────────────────────

export const uploadDraft = async (sessionId, file) => {
  const formData = new FormData();
  formData.append("file", file);

  const response = await axios.post(
    `${BASE_URL}/upload/${sessionId}`,
    formData,
    {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    }
  );
  return response.data;
};

export const removeDraft = async (sessionId) => {
  const response = await api.delete(`/upload/${sessionId}`);
  return response.data;
};

export const getUploadStatus = async (sessionId) => {
  const response = await api.get(`/upload/${sessionId}`);
  return response.data;
};