# AI ComplianceBot 🚀

An end-to-end AI-powered compliance assistant that ingests regulatory PDFs
and answers compliance queries using Retrieval-Augmented Generation (RAG).

## Features

- 📄 PDF ingestion (async via Celery)
- 🧠 RAG using ChromaDB + embeddings
- ⚡ Redis-backed task queue
- 🧵 Django REST API
- 🌐 Next.js admin dashboard
- 🐳 Dockerized deployment

## Tech Stack

- Backend: Django, DRF, Celery, Redis
- AI: LangChain, ChromaDB, SentenceTransformers
- Frontend: Next.js
- Infra: Docker, Docker Compose

## Architecture

See [ARCHITECTURE.md](./ARCHITECTURE.md)

---

## Run locally

```bash
docker compose up --build

Frontend → http://localhost:3000

Backend → http://localhost:8000
```
