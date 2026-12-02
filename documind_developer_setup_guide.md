# Documind — Developer Setup Guide

A step-by-step guide to running the **Documind** local Retrieval-Augmented Generation (RAG) API.

## 1. Prerequisites

Ensure the following tools are installed on your machine:

* **Python 3.11+** ([Download](https://www.python.org/downloads/))
* **Git** ([Download](https://git-scm.com/downloads))
* **PostgreSQL 16+ with `pgvector`** (or **Docker** to run it in a container)
* **Ollama** ([Download](https://ollama.com/download))

## 2. Clone the Repository

```bash
git clone https://github.com/michael01coder/RAG-API.git
cd RAG-API
```

### Project Structure

```text
RAG-API/
├── alembic/                 # Database migrations
├── alembic.ini              # Alembic configuration
├── requirements.txt         # Pinned Python dependencies
├── test_embedding.py        # Standalone embedding verification script
├── test_notes.txt           # Sample text file for testing ingestion
└── app/
    ├── main.py              # FastAPI entry point & CORS middleware
    ├── core/config.py       # Environment loading & default RAG settings
    ├── db/database.py       # SQLAlchemy engine & session setup
    ├── models/              # SQLAlchemy models (Document, Chunk)
    ├── schemas/             # Pydantic request/response schemas
    ├── services/            # Parser, Chunker, Embedding, Search, Answer
    └── api/routes/          # Endpoints (/health, /documents, /search, /ask)
```

## 3. Set Up the Python Environment

Create and activate a virtual environment, then install the dependencies.

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

*(If PowerShell blocks script execution, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first.)*

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Set Up PostgreSQL & `pgvector`

### Option A: Using Docker (Recommended)

1. Start a PostgreSQL 16 container with `pgvector` pre-installed:

   ```bash
   docker run --name documind-postgres \
     -e POSTGRES_USER=postgres \
     -e POSTGRES_PASSWORD=postgres \
     -e POSTGRES_DB=documind \
     -p 5432:5432 \
     -d pgvector/pgvector:pg16
   ```

2. Enable the `vector` extension inside the database:

   ```bash
   docker exec -it documind-postgres psql -U postgres -d documind -c "CREATE EXTENSION IF NOT EXISTS vector;"
   ```

### Option B: Local PostgreSQL Installation

1. Create a database named `documind`.
2. Connect to `documind` via `psql` or pgAdmin and run:

   ```sql
   CREATE EXTENSION IF NOT EXISTS vector;
   ```

## 5. Set Up Ollama

1. Pull the default LLM configured in `app/core/config.py`:

   ```bash
   ollama pull llama3.2:3b
   ```

2. Ensure the Ollama server is running (starts automatically on most OS installs, or run manually):

   ```bash
   ollama serve
   ```

## 6. Configure Environment Variables

Create a `.env` file in the project root directory (next to `alembic.ini`):

```dotenv
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/documind
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
# Comma-separated list of allowed frontend origins
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173
```

*(Update the password in `DATABASE_URL` if you used a custom PostgreSQL password. Model timeout, temperature, chunk size, and search limits are managed with sensible defaults in `app/core/config.py`.)*

## 7. Run Database Migrations

Apply the Alembic migrations to create the `documents` and `chunks` tables along with the HNSW vector index:

```bash
alembic upgrade head
```

## 8. Start the API Server

Run the FastAPI server using Uvicorn:

```bash
uvicorn app.main:app --reload
```

* **API Base URL:** `http://127.0.0.1:8000`
* **Interactive Swagger Docs:** `http://127.0.0.1:8000/docs`

## 9. Verify & Test the Endpoints

You can test the API directly from `http://127.0.0.1:8000/docs` or via `curl` using the included `test_notes.txt` file:

### 1. Health Check

```bash
curl http://127.0.0.1:8000/health
```

### 2. Upload a Document (`.pdf` or `.txt`)

```bash
curl -X POST "http://127.0.0.1:8000/documents/" \
  -F "title=Test Notes" \
  -F "description=Sample RAG ingestion" \
  -F "file=@./test_notes.txt"
```

*(On Windows PowerShell, use `curl.exe` instead of `curl`.)*

### 3. List, Update, or Delete Documents

* **List all:** `GET /documents/`
* **Get one:** `GET /documents/{document_id}`
* **Update metadata:** `PUT /documents/{document_id}`
* **Delete:** `DELETE /documents/{document_id}`

### 4. Semantic Search

```bash
curl -X POST "http://127.0.0.1:8000/search/" \
  -H "Content-Type: application/json" \
  -d '{"query": "How does chunking work?", "limit": 5, "min_similarity": 0.25}'
```

### 5. Ask a Question (RAG)

```bash
curl -X POST "http://127.0.0.1:8000/ask/" \
  -H "Content-Type: application/json" \
  -d '{"query": "Summarize the uploaded notes", "limit": 3, "min_similarity": 0.25}'
```

## 10. Troubleshooting

* **`ValueError: DATABASE_URL is not set`:** Ensure `.env` exists in the project root and contains a valid `DATABASE_URL`.
* **`vector` type does not exist:** Run `CREATE EXTENSION IF NOT EXISTS vector;` in your `documind` database before running `alembic upgrade head`.
* **CORS errors from a frontend:** Add your frontend URL to `CORS_ORIGINS` in `.env` (read by `app/main.py`).
* **Ollama connection error (`503` / `504`):** Confirm Ollama is running (`ollama list`) and `OLLAMA_MODEL` in `.env` matches a pulled model.
* **Slow first request:** On the first upload or search, `SentenceTransformers` downloads `all-MiniLM-L6-v2` (~90MB) from Hugging Face. Subsequent runs use the local cache.