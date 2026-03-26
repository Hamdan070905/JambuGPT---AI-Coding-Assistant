# rag/engine.py
# ─────────────────────────────────────────────
# WEEK 2 — RAG Engine
# Indexes PDFs/docs and retrieves relevant chunks
# Test: python rag/engine.py
# ─────────────────────────────────────────────

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import chromadb
from chromadb.utils import embedding_functions
from pypdf import PdfReader
import hashlib

# ── CONFIG ────────────────────────────────────
CHROMA_DIR  = "./data/chroma_db"
COLLECTION  = "jambugpt_docs"
EMBED_MODEL = "all-MiniLM-L6-v2"   # free, runs locally, fast
CHUNK_SIZE  = 500    # characters per chunk
CHUNK_OVERLAP = 50

# ── INIT CHROMA ───────────────────────────────
def get_collection():
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=EMBED_MODEL
    )
    collection = client.get_or_create_collection(
        name=COLLECTION,
        embedding_function=embed_fn,
        metadata={"hnsw:space": "cosine"}
    )
    return collection


# ── CHUNKING ──────────────────────────────────
def chunk_text(text: str, source: str) -> list[dict]:
    chunks = []
    start = 0
    idx = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        chunk = text[start:end].strip()
        if chunk:
            chunk_id = hashlib.md5(f"{source}_{idx}".encode()).hexdigest()
            chunks.append({
                "id": chunk_id,
                "text": chunk,
                "source": source,
                "chunk_idx": idx
            })
            idx += 1
        start = end - CHUNK_OVERLAP
    return chunks


# ── INGEST PDF ────────────────────────────────
def ingest_pdf(pdf_path: str) -> int:
    print(f"📄 Ingesting: {pdf_path}")
    reader = PdfReader(pdf_path)
    full_text = ""
    for page in reader.pages:
        full_text += page.extract_text() + "\n"

    chunks = chunk_text(full_text, source=os.path.basename(pdf_path))
    collection = get_collection()

    collection.upsert(
        ids=[c["id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        metadatas=[{"source": c["source"], "chunk": c["chunk_idx"]} for c in chunks]
    )
    print(f"✅ Indexed {len(chunks)} chunks from {pdf_path}")
    return len(chunks)


# ── INGEST TEXT ───────────────────────────────
def ingest_text(text: str, source_name: str = "pasted_text") -> int:
    chunks = chunk_text(text, source=source_name)
    collection = get_collection()
    collection.upsert(
        ids=[c["id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        metadatas=[{"source": c["source"], "chunk": c["chunk_idx"]} for c in chunks]
    )
    print(f"✅ Indexed {len(chunks)} chunks from '{source_name}'")
    return len(chunks)


# ── QUERY ─────────────────────────────────────
def query_rag(question: str, n_results: int = 4) -> dict:
    """Return relevant chunks + formatted context for LLM."""
    collection = get_collection()

    total = collection.count()
    if total == 0:
        return {"context": "", "sources": [], "found": False}

    results = collection.query(
        query_texts=[question],
        n_results=min(n_results, total)
    )

    docs     = results["documents"][0]
    metas    = results["metadatas"][0]
    sources  = list(set(m["source"] for m in metas))

    context = "\n\n---\n\n".join(
        f"[Source: {m['source']}]\n{doc}"
        for doc, m in zip(docs, metas)
    )

    return {
        "context": context,
        "sources": sources,
        "found": bool(docs)
    }


# ── RAG-AUGMENTED PROMPT ──────────────────────
def build_rag_message(question: str) -> tuple[str, list]:
    """Inject RAG context into the user message."""
    rag = query_rag(question)

    if not rag["found"]:
        return question, []

    augmented = f"""Use the following documentation to answer the question.
If the docs don't contain the answer, say so and answer from your knowledge.

## Retrieved Documentation:
{rag['context']}

## Question:
{question}"""

    return augmented, rag["sources"]


# ── LIST DOCS ─────────────────────────────────
def list_indexed_docs() -> list:
    collection = get_collection()
    if collection.count() == 0:
        return []
    results = collection.get(include=["metadatas"])
    sources = list(set(m["source"] for m in results["metadatas"]))
    return sources


# ── CLEAR DB ──────────────────────────────────
def clear_db():
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    client.delete_collection(COLLECTION)
    print("🗑️ RAG database cleared.")


# ── SELF TEST ─────────────────────────────────
if __name__ == "__main__":
    print("🧪 Testing RAG Engine...")

    # Index a sample coding doc
    sample = """
    FastAPI is a modern, fast web framework for building APIs with Python.
    It is based on standard Python type hints and supports async/await natively.

    To install FastAPI:
    pip install fastapi uvicorn

    Basic example:
    from fastapi import FastAPI
    app = FastAPI()

    @app.get("/")
    def read_root():
        return {"Hello": "World"}

    Run with: uvicorn main:app --reload

    FastAPI automatically generates OpenAPI docs at /docs and /redoc.
    It is one of the fastest Python frameworks, rivaling NodeJS and Go.
    """

    ingest_text(sample, "fastapi_intro")

    result = query_rag("How do I install and run FastAPI?")
    print("\n📦 RAG Query Result:")
    print(f"   Sources: {result['sources']}")
    print(f"   Context (first 300 chars): {result['context'][:300]}...")
    print("\n✅ RAG Engine working!")
