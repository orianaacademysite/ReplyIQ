"""
Embedding service using sentence-transformers (all-MiniLM-L6-v2).
Runs locally — zero API cost. 384-dimensional vectors stored in pgvector.
"""
import numpy as np
from sentence_transformers import SentenceTransformer
from sqlalchemy.orm import Session
from sqlalchemy import text
from config.models import EMBEDDING_MODEL

# Lazy-load model (first call downloads ~80MB, then cached)
_model = None

MODEL_NAME = EMBEDDING_MODEL
EMBEDDING_DIM = 384


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        print(f"[Embeddings] Loading model: {MODEL_NAME}...")
        _model = SentenceTransformer(MODEL_NAME)
        print(f"[Embeddings] Model loaded successfully.")
    return _model


def generate_embedding(text_input: str) -> list[float]:
    """Generate a 384-dim embedding vector for the given text."""
    if not text_input or not text_input.strip():
        return [0.0] * EMBEDDING_DIM

    model = _get_model()
    # Truncate to 256 tokens worth of text (~1200 chars) for efficiency
    truncated = text_input[:1200]
    embedding = model.encode(truncated, normalize_embeddings=True)
    return embedding.tolist()


def generate_embeddings_batch(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for multiple texts in a single batch."""
    if not texts:
        return []

    model = _get_model()
    truncated = [t[:1200] if t else "" for t in texts]
    embeddings = model.encode(truncated, normalize_embeddings=True, batch_size=32)
    return [e.tolist() for e in embeddings]


def semantic_search(query_text: str, db: Session, table: str = "faq_embeddings",
                    join_table: str = "faqs", top_k: int = 3,
                    user_id: int = None) -> list[dict]:
    """
    Find the top-K most similar records using pgvector cosine distance.
    Returns list of {id, similarity, ...joined_fields}.
    """
    query_embedding = generate_embedding(query_text)

    # Build raw SQL for pgvector cosine distance search
    # <=> is cosine distance in pgvector (lower = more similar)
    user_filter = f"AND j.user_id = {user_id}" if user_id else ""

    sql = text(f"""
        SELECT j.id, j.question, j.answer,
               1 - (e.embedding <=> :query_vec::vector) AS similarity
        FROM {table} e
        JOIN {join_table} j ON e.{join_table[:-1]}_id = j.id
        WHERE 1=1 {user_filter}
        ORDER BY e.embedding <=> :query_vec::vector
        LIMIT :top_k
    """)

    result = db.execute(sql, {
        "query_vec": str(query_embedding),
        "top_k": top_k,
    })

    matches = []
    for row in result:
        matches.append({
            "id": row[0],
            "question": row[1],
            "answer": row[2],
            "similarity": float(row[3]),
        })

    return matches


def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    """Compute cosine similarity between two vectors."""
    a = np.array(vec_a)
    b = np.array(vec_b)
    dot = np.dot(a, b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(dot / (norm_a * norm_b))
