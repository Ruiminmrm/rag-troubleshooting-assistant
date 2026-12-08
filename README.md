# Test-Log Troubleshooting Assistant (RAG)

An AI assistant that helps test and R&D engineers troubleshoot failures. Ask a question in plain English; it searches engineering documentation and test logs, and answers with a likely cause, next steps, and the sources it used.

![Screenshot of the chat UI](docs/screenshot.png)

## How it works

```text
Ingest (once):   docs + test logs → chunk → embed → PostgreSQL + pgvector
Each question:   React UI → FastAPI /ask → SQL vector search (top-k chunks)
                 → LLM answers only from those chunks → answer + cited sources
```

| Part | Tool |
| --- | --- |
| Embeddings | sentence-transformers `all-MiniLM-L6-v2` (384 dims, runs on CPU) |
| Database | PostgreSQL 16 + pgvector: `documents` and `chunks` tables, HNSW index |
| Retrieval | SQL: `JOIN` + `doc_type` filter + `ORDER BY embedding <=> query` |
| Generation | Any OpenAI-compatible chat model (OpenAI API or local Ollama) |
| API | Python, FastAPI (`/ask`, `/stats`, `/health`) |
| Frontend | React (Vite) |
| Ops | Docker Compose, GitHub Actions CI (pytest + frontend build) |

## Results

Retrieval is evaluated on 20 hand-labelled questions (`backend/eval/questions.jsonl`): a hit means the file that answers the question is in the top 3 results.

| Setting | Hit rate@3 |
| --- | --- |
| Chunk size 800, overlap 100 | [X]% |
| Chunk size 400, overlap 50 | [Y]% |

## Run it

Prerequisites: Docker, Python 3.11+, Node.js 20.19+.

```bash
cp .env.example .env              # add an OpenAI key, or point to Ollama
docker compose up -d db           # PostgreSQL + pgvector, schema created automatically

cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python -m rag.download_data       # sample logs from Loghub
python -m rag.ingest              # chunk, embed, store
uvicorn rag.api:app --reload      # API on http://localhost:8000/docs

cd ../frontend && npm install && npm run dev   # UI on http://localhost:5173
```

Evaluate and test:

```bash
cd backend
python -m rag.evaluate
python -m pytest -v
```

Or run the API in Docker too: `docker compose up --build`.

## Design choices

- **pgvector instead of a separate vector database:** documents, metadata and vectors live in one relational database, so filtering and joins are plain SQL.
- **Logs are chunked by lines, docs by characters with overlap:** a log line is never split, and prose keeps context across chunk borders.
- **Idempotent ingestion:** each file is written in one transaction that replaces its old chunks, so re-running never duplicates data.
- **Grounded answers:** the model is told to answer only from the retrieved context, cite sources, and say when it does not know (`temperature=0`).
- **Fast, offline CI:** the embedding model loads lazily, and API tests replace retrieval and the LLM with fakes, so CI needs no database, model download or API key.

## Next steps

- Hybrid search (keyword + vector) for exact error codes and block IDs.
- Connect live CI and test-system logs instead of static files.
- Collect user feedback on answers and add it to the evaluation set.
- Turn it into an agent that suggests the next troubleshooting action or opens a ticket.

## Data

Sample logs come from [Loghub](https://github.com/logpai/loghub) (free for research and academic use). The troubleshooting guides in `data/docs/` were written for this project.
