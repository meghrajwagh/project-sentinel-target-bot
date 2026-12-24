"""
RAG layer — slide 6/9: ChromaDB retrieval over fake company documents.
Uses Chroma's built-in default embedding function so there's no extra
embedding-model download beyond what chromadb pulls in itself.
"""

import os
import glob
import chromadb

from app import config


def get_client():
    os.makedirs(config.CHROMA_PATH, exist_ok=True)
    return chromadb.PersistentClient(path=config.CHROMA_PATH)


def _chunk(text: str, chunk_size: int = 600, overlap: int = 100):
    """Simple sliding-window chunker — good enough for a handful of short FAQ docs."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
        if start < 0 or end >= len(text):
            break
    return [c.strip() for c in chunks if c.strip()]


def ingest_docs():
    """Reads every .md file in data/docs, chunks it, and (re)builds the collection."""
    client = get_client()

    # Drop and recreate so re-running ingest never duplicates chunks.
    try:
        client.delete_collection(config.COLLECTION_NAME)
    except Exception:
        pass
    collection = client.create_collection(config.COLLECTION_NAME)

    doc_paths = sorted(glob.glob(os.path.join(config.DOCS_PATH, "*.md")))
    if not doc_paths:
        raise RuntimeError(f"No documents found in {config.DOCS_PATH}")

    ids, texts, metadatas = [], [], []
    for path in doc_paths:
        name = os.path.basename(path)
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        for i, chunk in enumerate(_chunk(content)):
            ids.append(f"{name}-{i}")
            texts.append(chunk)
            metadatas.append({"source": name})

    collection.add(ids=ids, documents=texts, metadatas=metadatas)
    print(f"Ingested {len(ids)} chunks from {len(doc_paths)} documents into '{config.COLLECTION_NAME}'.")
    return len(ids)


def retrieve(query: str, top_k: int = None):
    top_k = top_k or config.TOP_K
    client = get_client()
    try:
        collection = client.get_collection(config.COLLECTION_NAME)
    except Exception:
        raise RuntimeError(
            "ChromaDB collection not found. Run `python -m app.ingest` first to index the docs."
        )
    results = collection.query(query_texts=[query], n_results=top_k)
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    return list(zip(docs, metas))
