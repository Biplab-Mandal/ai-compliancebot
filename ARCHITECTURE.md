# System Architecture – AI ComplianceBot

## High-Level Flow

User  
→ Next.js Admin UI  
→ Django REST API  
→ Redis (Message Broker)  
→ Celery Worker (Async Tasks)  
→ PDF Chunking & Embeddings  
→ ChromaDB (Vector Store)  
→ LLM (RAG-based Answer)  
→ Response to User

---

## Components Breakdown

### 1. Frontend (Next.js)

- Admin dashboard to upload PDFs
- Trigger document processing
- Ask compliance-related questions
- Displays answers with confidence score

### 2. Backend (Django + DRF)

- REST APIs for:
  - Document upload
  - Processing trigger
  - Query handling
- Acts as orchestrator between UI and async workers

### 3. Celery + Redis

- Redis acts as message broker
- Celery processes PDFs asynchronously
- Prevents long-running tasks from blocking API requests

### 4. RAG Pipeline

- PDFs loaded and split into chunks
- Chunks embedded using SentenceTransformers
- Stored in ChromaDB vector store
- Query-time retrieval injects context into LLM

### 5. Vector Database (ChromaDB)

- Persistent vector storage
- Enables semantic search over compliance documents
- Ensures factual grounding and reduces hallucination

---

## Why This Architecture?

- ✅ Scalable (async ingestion)
- ✅ Production-style (background workers)
- ✅ AI-safe (RAG prevents hallucinations)
- ✅ Dockerized (reproducible deployment)

This architecture mirrors real-world enterprise AI systems used in compliance,
banking, and regulatory intelligence platforms.
