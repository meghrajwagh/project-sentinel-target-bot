"""
Run this once (and again any time you edit the docs in data/docs/) to
(re)build the ChromaDB index:

    python -m app.ingest
"""

from app.rag import ingest_docs

if __name__ == "__main__":
    ingest_docs()
