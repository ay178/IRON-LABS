"""Optional RAG over cached SEC filings using ChromaDB + sentence-transformers.

Member 3 can pre-index every cached filing; agents query for top-k chunks.
"""
import os
import hashlib
from typing import List

from agent import config

_CHROMA_DIR = os.path.join(config.DATA_DIR, "chroma")
os.makedirs(_CHROMA_DIR, exist_ok=True)
_collection = None
_embedder = None


def _get_collection():
    global _collection
    if _collection is not None:
        return _collection
    try:
        import chromadb
        client = chromadb.PersistentClient(path=_CHROMA_DIR)
        _collection = client.get_or_create_collection("sec_filings")
        return _collection
    except Exception:
        return None


def _get_embedder():
    global _embedder
    if _embedder is not None:
        return _embedder
    try:
        from sentence_transformers import SentenceTransformer
        _embedder = SentenceTransformer("all-MiniLM-L6-v2")
        return _embedder
    except Exception:
        return None


def _chunk_text(text: str, size: int = 1000, overlap: int = 200):
    chunks = []
    i = 0
    while i < len(text):
        chunks.append(text[i:i + size])
        i += size - overlap
    return chunks


def index_filing(ticker: str, form: str, year: int, text: str) -> int:
    col = _get_collection()
    emb = _get_embedder()
    if col is None or emb is None or not text:
        return 0
    chunks = _chunk_text(text)
    ids = [hashlib.sha1(f"{ticker}-{form}-{year}-{i}".encode()).hexdigest() for i in range(len(chunks))]
    metas = [{"ticker": ticker, "form": form, "year": year} for _ in chunks]
    vecs = emb.encode(chunks).tolist()
    col.upsert(ids=ids, embeddings=vecs, documents=chunks, metadatas=metas)
    return len(chunks)


def retrieve(query: str, k: int = 5, ticker: str = None) -> List[str]:
    col = _get_collection()
    emb = _get_embedder()
    if col is None or emb is None or not query:
        return []
    where = {"ticker": ticker.upper()} if ticker else None
    try:
        vec = emb.encode([query]).tolist()[0]
        res = col.query(query_embeddings=[vec], n_results=k, where=where)
        docs = res.get("documents", [[]])[0]
        return docs
    except Exception:
        return []
