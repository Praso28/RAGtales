# RAGtales: AI-Assisted Book Writing with RAG

[![CI](https://github.com/Praso28/RAGtales/actions/workflows/ci.yml/badge.svg)](https://github.com/Praso28/RAGtales/actions/workflows/ci.yml) ![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white) ![React](https://img.shields.io/badge/React_19-61DAFB?logo=react&logoColor=black) ![ChromaDB](https://img.shields.io/badge/ChromaDB-vector_store-orange) ![License](https://img.shields.io/badge/License-Apache_2.0-blue)

RAGtales turns an author's own research documents into a book. You upload sources, it indexes them for retrieval, and it drafts outlines and chapters grounded in that material, which you then refine section by section in a chat-style editor.

**Live demo:** https://frontend-eight-eosin-72.vercel.app (backend on Render's free tier, so the first request after idle can take about a minute)

## 🚀 Key Features

- **RAG over your own sources**: upload PDF and DOCX files; they are parsed (`pypdf`, `python-docx`), chunked, embedded locally with Sentence-Transformers (`all-MiniLM-L6-v2`) and stored in **ChromaDB** for similarity search.
- **Grounded generation**: a generator service retrieves relevant chunks and asks the LLM for structured book outlines and chapter drafts.
- **Pluggable LLM providers**: Phi-4 (Azure, OpenAI-compatible API), Gemini, OpenAI or a local **Ollama** model, chosen with one `LLM_PROVIDER` setting.
- **Human-in-the-loop editing**: a chat interface for section-level regeneration, plus style analysis and a tone-rewriting pass.
- **Originality checks**: an originality service compares generated text against the source material.
- **Projects, auth and export**: JWT auth, per-project storage, and PDF export with ReportLab.

## 🏗️ Architecture

```mermaid
flowchart LR
    U[React 19 + Vite UI] -->|REST| A[FastAPI]
    A --> P[Parser<br/>pypdf, python-docx]
    P --> E[Sentence-Transformers<br/>embeddings]
    E --> C[(ChromaDB)]
    A --> R[RAG service] --> C
    R --> G[Generator / chat / humanizer]
    G --> L{{LLM provider<br/>Phi-4, Gemini, OpenAI, Ollama}}
    A --> D[(PostgreSQL or SQLite<br/>SQLAlchemy + Alembic)]
```

## 🛠️ Technology Stack

| Domain | Technologies Used |
| :--- | :--- |
| **Backend API** | Python, FastAPI, Uvicorn, SQLAlchemy (async), Alembic, JWT |
| **Frontend** | React 19, Vite |
| **Retrieval** | ChromaDB, Sentence-Transformers |
| **LLMs** | Phi-4 (Azure), Gemini, OpenAI, Ollama |
| **Data** | PostgreSQL (Docker) or SQLite (local) |
| **DevOps** | Docker Compose, Render (backend), Vercel (frontend) |

## 🏃‍♂️ Getting Started

### Quick Start (Docker)

```bash
docker-compose up --build
```

- **Frontend UI**: `http://localhost:5173`
- **Backend API docs**: `http://localhost:8080/docs`
- **ChromaDB**: `http://localhost:8000`

Set `LLM_PROVIDER` (`phi4`, `gemini`, `openai` or `ollama`) and the matching key. For a fully local setup, use `LLM_PROVIDER=ollama` with Ollama running on the host (default model `qwen2.5:7b`).

### Local Development Setup

#### 1. Backend (FastAPI)
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080  # the frontend expects the API on 8080
```

#### 2. Frontend (React)
```bash
cd frontend
npm install
npm run dev
```

### Running the tests

```bash
cd backend
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q
```

The suite runs against a throwaway SQLite database and covers config validation, auth, and per-user data isolation. CI runs it plus the frontend lint and build on every pull request.

## 🔐 Configuration & Deployment

All settings are environment variables; see [`.env.example`](.env.example) for the full list.

| Variable | Purpose |
| :--- | :--- |
| `DATABASE_URL` | PostgreSQL (`postgresql+asyncpg://…`) or SQLite (`sqlite+aiosqlite:///…`) |
| `SECRET_KEY` | Signs login tokens. **Required in production**: the API refuses to start with the default or a key under 32 characters |
| `ENVIRONMENT` | `production` enables the check above (automatic on Render) |
| `CORS_ORIGINS` | Comma-separated frontend origins allowed to call the API |
| `LLM_PROVIDER` + key | `phi4`, `gemini`, `openai` or `ollama` |
| `MAX_UPLOAD_MB` | Per-file upload limit (default 20 MB; PDF, DOCX, TXT, EPUB accepted) |

**Backend (Render)**: `render.yaml` defines the Docker service, generates a random `SECRET_KEY` on first deploy and health-checks `/health`. Set `DATABASE_URL`, `CORS_ORIGINS` and your LLM key in the dashboard. Run `alembic upgrade head` against the database once before first use.

**Frontend (Vercel)**: deploy `frontend/` and set `VITE_API_URL` to the backend URL.

## 🛡️ Future Roadmap

- **Multi-Agent Coordination**: Transitioning the rigid generation pipeline into an autonomous multi-agent system (using LangGraph/CrewAI) featuring specialized `Researcher`, `Writer`, and `Editor` agents.
- **Observability (LLMOps)**: Integration with OpenTelemetry for deep tracing of token usage, latency, and context-retrieval scores.