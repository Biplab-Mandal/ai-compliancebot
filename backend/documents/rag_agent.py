import os
import chromadb
import redis
import hashlib
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate

# =========================
# Redis Cache
# =========================
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),

    port=6379,
    db=0,
    decode_responses=True
)

CACHE_TTL = 60 * 60  # 1 hour


def make_cache_key(question: str) -> str:
    hashed = hashlib.md5(question.lower().encode()).hexdigest()
    return f"rag:{hashed}"


# =========================
# ChromaDB
# =========================
CHROMA_PATH = os.path.join(os.getcwd(), "chroma_db")

client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_or_create_collection("compliance_docs")


# =========================
# Prompt Template
# =========================
TEMPLATE = """
You are a compliance assistant.

Rules (MUST FOLLOW STRICTLY):
1. Answer ONLY using the provided context.
2. Do NOT add explanations, assumptions, or interpretations.
3. If the answer is NOT explicitly stated in the context, respond with EXACTLY:
   "The document does not provide this information."
4. Do not add anything before or after that sentence.

Context:
{context}

Question:
{question}

Answer:
"""

prompt = PromptTemplate(
    input_variables=["context", "question"],
    template=TEMPLATE,
)


# =========================
# 🔥 Load LLM ONCE (FAST)
# =========================
llm = OllamaLLM(
    model="phi3:mini",
    temperature=0,
    num_ctx=1024,
    num_predict=128
)


# =========================
# Query Agent (CACHED)
# =========================
def query_agent(question: str) -> dict:
    cache_key = make_cache_key(question)

    # 🔥 1. CACHE CHECK
    cached = redis_client.get(cache_key)
    if cached:
        print("⚡ Cache HIT")
        return eval(cached)

    print("🐢 Cache MISS — running RAG")

    # 2. Vector Search (FAST)
    results = collection.query(
        query_texts=[question],
        n_results=2,  # 🚀 speed optimized
        include=["documents", "distances"]
    )

    if not results["documents"] or not results["documents"][0]:
        result = {
            "answer": "No relevant information found in documents.",
            "sources": [],
            "confidence": 0
        }
        redis_client.setex(cache_key, CACHE_TTL, str(result))
        return result

    docs = results["documents"][0]
    distances = results["distances"][0]

    # =========================
    # Context Hard Limit
    # =========================
    MAX_CHARS = 2000
    context = ""

    for doc in docs:
        if len(context) + len(doc) > MAX_CHARS:
            break
        context += doc + "\n\n"

    # =========================
    # Confidence Calculation
    # =========================
    avg_distance = sum(distances) / len(distances)
    confidence = int((1 - avg_distance) * 100)
    confidence = max(30, min(95, confidence))  # realistic clamp

    final_prompt = prompt.format(
        context=context,
        question=question
    )

    answer = llm.invoke(final_prompt).strip()

    if answer == "The document does not provide this information.":
        result = {
            "answer": answer,
            "sources": [],
            "confidence": 0
        }
        redis_client.setex(cache_key, CACHE_TTL, str(result))
        return result

    result = {
        "answer": answer,
        "sources": docs,
        "confidence": confidence
    }

    # 🔥 3. SAVE TO CACHE
    redis_client.setex(cache_key, CACHE_TTL, str(result))

    return result
