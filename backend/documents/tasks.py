from celery import shared_task
from .models import Document
import os

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
import chromadb

# =========================
# ChromaDB Configuration
# =========================

CHROMA_PATH = os.path.join(os.getcwd(), "chroma_db")

client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_or_create_collection(
    name="compliance_docs",
    metadata={"hnsw:space": "cosine"}
)

# Embedding model
embedder = SentenceTransformer("all-MiniLM-L6-v2")


# =========================
# Celery Task (FIXED)
# =========================

@shared_task  # ❌ NO bind=True
def process_pdf(doc_id: int):
    """
    Background task:
    Load PDF → chunk → embed → store in ChromaDB
    """
    try:
        doc = Document.objects.get(id=doc_id)
        pdf_path = doc.file.path

        print(f"📄 Processing PDF in background: {pdf_path}")

        # Load PDF
        loader = PyPDFLoader(pdf_path)
        pages = loader.load()

        # Split into chunks
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=800,
            chunk_overlap=150
        )

        chunks = []
        for p in pages:
            chunks.extend(splitter.split_text(p.page_content))

        print(f"🔹 Created {len(chunks)} chunks")

        # Generate IDs + metadata
        ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
        metadatas = [
            {"source": doc.title, "doc_id": doc_id, "chunk": i}
            for i in range(len(chunks))
        ]

        embeddings = embedder.encode(chunks).tolist()

        # Store in ChromaDB
        collection.add(
            ids=ids,
            documents=chunks,
            metadatas=metadatas,
            embeddings=embeddings
        )

        doc.processed = True
        doc.save()

        print("✅ PDF ingestion completed successfully")

    except Document.DoesNotExist:
        print("❌ Document not found")

    except Exception as e:
        print("❌ Error processing PDF:", e)
