# 🧭 PaperPilot

**An AI-powered research guidance assistant for deep learning beginners**, built using Retrieval-Augmented Generation (RAG) from scratch — no LangChain, fully custom pipeline.

PaperPilot helps students who are new to ML/DL research understand how accepted research papers are structured, how to write strong methodology and results sections, and how to improve their own draft papers — grounded in real landmark papers and expert writing guides.

---

## ✨ Features

- 💬 **ChatGPT-style interface** — clean, dark-mode chat UI built with React
- 📚 **Knowledge base** of 15 landmark deep learning papers + 5 research writing guides
- 📄 **Upload your own draft** — get feedback grounded in real accepted papers
- 🔍 **Custom hybrid chunking** — section-aware splitting (Abstract, Methodology, Results, etc.) with fuzzy keyword matching and position-based inference, not just fixed-size chunks
- 🏷️ **Rich metadata per chunk** — paper name, section, subsection, page number, year
- 💾 **Persistent vector storage** with ChromaDB
- 🧠 **Session-based chat memory** — maintains conversation context
- 📖 **Source citations** — every answer shows exactly which paper/section it came from

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React (Vite) |
| Backend | FastAPI |
| PDF Extraction | PyMuPDF |
| Chunking | Custom Python (hybrid section-based + fallback) |
| Embeddings | `BAAI/bge-base-en-v1.5` (sentence-transformers) |
| Vector Database | ChromaDB |
| LLM | OpenAI GPT API |

---

## 🏗️ Architecture

### Ingestion Pipeline (one-time setup)
PDF → Text Extraction (PyMuPDF)

→ Section Detection (exact match → fuzzy keywords → position inference → fallback)

→ Chunking (section-based, 1500 char max, 150 char overlap)

→ Embedding (BAAI/bge-base-en-v1.5)

→ Storage (ChromaDB with metadata)

### Retrieval Pipeline (every query)
User Query → Embed Query → Similarity Search in ChromaDB

→ Filter low-relevance chunks (score < 0.45)

→ Build prompt (system + history + context)

→ OpenAI GPT API → Response + Source Citations

---

## 📂 Project Structure
paperpilot/

├── backend/

│   ├── ingestion/      # PDF extraction, section detection, chunking, embedding

│   ├── retrieval/       # ChromaDB client, retriever, prompt builder

│   ├── chat/             # Session management, chat orchestration

│   ├── api/              # FastAPI routes

│   ├── papers/           # Knowledge base PDFs

│   └── main.py

├── frontend/

│   └── src/

│       ├── components/   # React UI components

│       ├── services/     # API client

│       └── styles/

└── scripts/

├── download_papers.py   # Auto-downloads the 20 knowledge base PDFs

└── ingest_papers.py     # Runs the full ingestion pipeline

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- An OpenAI API key

### 1. Clone the repo
```bash
git clone https://github.com/<your-username>/paperpilot.git
cd paperpilot
```

### 2. Backend setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

pip install -r requirements.txt
```

Create `backend/.env` (copy from `.env.example`):
```env
OPENAI_API_KEY=your_openai_key_here
CHROMA_DB_PATH=./chromadb_store
EMBEDDING_MODEL=BAAI/bge-base-en-v1.5
GPT_MODEL=gpt-4o-mini
MAX_TOKENS=1000
TOP_K_RESULTS=5
```

### 3. Download and ingest the knowledge base
```bash
cd ..
python scripts/download_papers.py
python scripts/ingest_papers.py
```

### 4. Start the backend
```bash
cd backend
uvicorn main:app --reload
```

### 5. Frontend setup
```bash
cd frontend
npm install
```

Create `frontend/.env`:
```env
VITE_API_BASE_URL=http://localhost:8000
```

```bash
npm run dev
```

Open `http://localhost:5173` 🎉

---

## 📚 Knowledge Base

**Landmark DL Papers:** Attention Is All You Need, ResNet, GAN, BERT, AlexNet, Dropout, Adam, U-Net, YOLO, GPT-3, VGGNet, Batch Normalization, Word2Vec, DDPM, Vision Transformer

**Writing Guides:** How to Write a Great Research Paper, NeurIPS Reviewer Guidelines, ICML Submission Guidelines, Writing Good ML Papers, Common Mistakes in ML Papers

---

## 🔮 Future Improvements

- Multi-user authentication and persistent (non in-memory) chat history
- Support for additional ML subdomains beyond deep learning
- Side-by-side comparison view between user draft and reference papers
- Re-ranking with a cross-encoder for improved retrieval precision

---

## 📄 License

MIT