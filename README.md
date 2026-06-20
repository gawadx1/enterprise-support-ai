# Enterprise Customer Support AI

[![CI/CD Pipeline](https://github.com/yourusername/enterprise-customer-support-ai/actions/workflows/deploy.yml/badge.svg)](https://github.com/yourusername/enterprise-customer-support-ai/actions/workflows/deploy.yml)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/)
[![React 19](https://img.shields.io/badge/react-19-61DAFB.svg)](https://react.dev/)
[![License MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A production-ready, full-stack enterprise customer support chatbot powered by **Retrieval-Augmented Generation (RAG)**, **LangChain**, and a local **LLM (Ollama)**. The system automatically routes queries to the correct product knowledge base, maintains conversation memory, and provides structured responses with recommended actions.

---

## Features

-   **Multi-Knowledge Base RAG** — Three product KBs (Laptops, Phones, Software) with automatic query routing via keyword matching
-   **Local LLM Integration** — Uses Ollama (default: `llama3.1:8b`) for fully offline, private AI inference
-   **Conversation Memory** — Per-session LangChain `ConversationBufferMemory` with persistence across messages
-   **Support Tools** — Warranty checker, ticket creator, and order status tracker with structured outputs
-   **Structured JSON Responses** — Every response includes category, answer, recommended action, ticket flag, and sources
-   **Enterprise UI** — Dark-mode SaaS dashboard with chat interface and admin analytics
-   **Docker Support** — One-command local setup with `docker-compose up`
-   **Swagger Documentation** — Auto-generated API docs at `/docs` and `/redoc`
-   **CI/CD Ready** — GitHub Actions pipeline with linting, testing, and build verification

---

## Architecture

```mermaid
flowchart TD
    User[User / Browser] --> Frontend[React + Vite + TailwindCSS]
    Frontend --> API[FastAPI /api/*]
    API --> Router[Query Router]
    Router --> KB1[Laptop KB]
    Router --> KB2[Phone KB]
    Router --> KB3[Software KB]
    KB1 --> VS[FAISS Vector Store]
    KB2 --> VS
    KB3 --> VS
    VS --> Agent[LangChain Support Agent]
    Agent --> LLM[ChatOllama]
    Agent --> Tools[Warranty / Ticket / Order Tools]
    Agent --> Memory[ConversationBufferMemory]
    LLM --> Response[Structured JSON Response]
    Response --> Frontend
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | React 19, TypeScript, Vite 6, TailwindCSS 3, React Query 5, React Router 7, Axios |
| **Backend** | Python 3.11, FastAPI, LangChain 0.3, LangChain-Ollama, FAISS, Pydantic 2 |
| **LLM** | Ollama (default: `llama3.1:8b`, configurable via env) |
| **Vector Store** | FAISS with `all-MiniLM-L6-v2` embeddings |
| **Infrastructure** | Docker, Docker Compose, GitHub Actions |
| **Deployment** | Vercel (frontend), Render / Railway / Fly.io (backend) |

---

## Project Structure

```
enterprise-customer-support-ai/
├── .github/workflows/deploy.yml
├── backend/
│   ├── app/
│   │   ├── api/routes.py           # FastAPI endpoints
│   │   ├── models/schemas.py       # Pydantic request/response models
│   │   ├── services/
│   │   │   ├── agent.py            # Core LangChain RAG agent
│   │   │   └── router.py           # Query-to-KB router
│   │   ├── tools/                  # Support tools
│   │   │   ├── warranty.py
│   │   │   ├── ticket.py
│   │   │   └── order_status.py
│   │   ├── memory/manager.py       # Conversation memory
│   │   ├── vectorstore/store.py    # FAISS management
│   │   ├── config.py               # Settings (env vars)
│   │   ├── exceptions.py           # Custom exceptions
│   │   ├── logging_config.py       # Logging setup
│   │   └── main.py                 # FastAPI app entry point
│   ├── data/                       # Knowledge base documents
│   ├── tests/                      # pytest suite
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── pages/                  # ChatPage, AdminPage
│   │   ├── components/             # ChatMessage, ChatInput, Sidebar, etc.
│   │   ├── hooks/                  # useChat, useAdmin
│   │   ├── services/api.ts         # Axios client
│   │   ├── types/index.ts          # Shared TypeScript types
│   │   ├── context/                # SessionContext
│   │   └── App.tsx
│   ├── vercel.json
│   ├── package.json
│   └── .env.example
├── docker-compose.yml
├── LICENSE
└── README.md
```

---

## Installation

### Prerequisites

-   Python 3.11+
-   Node.js 20+
-   [Ollama](https://ollama.ai) installed locally with the model pulled:
    ```bash
    ollama pull llama3.1:8b
    ```

### 1. Clone and Configure

```bash
git clone https://github.com/yourusername/enterprise-customer-support-ai.git
cd enterprise-customer-support-ai
cp backend/.env.example backend/.env
```

### 2. Backend Setup

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API: `http://localhost:8000` | Docs: `http://localhost:8000/docs`

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

UI: `http://localhost:5173`

### 4. Docker (Alternative)

```bash
docker-compose up --build
```

---

## API Endpoints

| Method | Path | Description | Request Body |
|--------|------|-------------|-------------|
| `POST` | `/chat` | Send a message to the AI agent | `{ session_id, message }` |
| `POST` | `/create-ticket` | Create a support ticket | `{ issue }` |
| `POST` | `/check-warranty` | Check product warranty | `{ product_name }` |
| `POST` | `/clear-session` | Clear a chat session | `{ session_id }` |
| `GET` | `/health` | Health check | — |
| `GET` | `/admin/stats` | Admin statistics | — |

### Example

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id": "demo-123", "message": "My Galaxy phone is overheating"}'
```

Response:

```json
{
  "category": "Phones",
  "answer": "If your Galaxy phone is overheating, stop using it immediately...",
  "recommended_action": "Remove the phone case and move to a cooler environment",
  "ticket_required": false,
  "sources": ["phones"]
}
```

---

## Testing

```bash
cd backend
python -m pytest tests/ -v --cov=app --cov-report=term-missing
c
```

Covers: tools (16 tests), memory (11 tests), router (12 tests), API (10 tests). Target: **80%+ coverage**.

```bash
cd frontend
npx tsc --noEmit
npm run build
```

---

## Deployment

### Frontend (Vercel)

1. Import repo into Vercel, set root to `frontend/`.
2. Vercel auto-detects Vite. Set env `VITE_API_URL` to your backend URL.
3. Deploy. SPA routing handled by `vercel.json`.

### Backend (Render / Railway / Fly.io)

| Platform | Build Command | Start Command |
|----------|---------------|---------------|
| Render | `pip install -r requirements.txt` | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Railway | Auto-detected | Auto-detected |
| Fly.io | `fly launch` in `backend/` | Set via `fly.toml` |

Requires a running Ollama instance (self-hosted or cloud).

---

## Environment Variables

### Backend (`backend/.env`)

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama API endpoint |
| `OLLAMA_MODEL` | `llama3.1:8b` | Model for inference |
| `OLLAMA_API_KEY` | _(empty)_ | API key for auth'd endpoints |
| `CORS_ORIGINS` | `http://localhost:5173,http://localhost:3000` | Allowed origins |
| `RATE_LIMIT` | `30` | Max requests/minute |
| `LOG_LEVEL` | `INFO` | Logging level |

### Frontend (`frontend/.env`)

| Variable | Description |
|----------|-------------|
| `VITE_API_URL` | Backend URL (for production builds) |

---

## Future Improvements

- WebSocket streaming for token-by-token responses
- JWT authentication with role-based access
- PostgreSQL for persistent session storage
- Knowledge base upload via admin UI
- Conversation export (PDF/CSV)
- Multi-language i18n support
- Real-time analytics dashboard

---

## License

[MIT](LICENSE)
