"""
Agent 1: Classifier — Embedding-based email classification and priority detection.
Replaces BART MNLI zero-shot calls with local cosine similarity over reference embeddings.
"""
from embeddings.embedding_service import generate_embedding, cosine_similarity
from monitoring.logger import get_logger

log = get_logger("classifier")

# Reference label embeddings (generated once, cached in memory)
_category_embeddings = {}
_priority_embeddings = {}

CATEGORIES = [
    "Client Request",
    "Support Email",
    "Partnership Request",
    "Promotion",
    "Newsletter",
    "Notification",
    "Personal",
    "Other",
]

PRIORITY_DESCRIPTIONS = {
    "High": "urgent important critical deadline asap immediately",
    "Medium": "normal standard request follow-up question",
    "Low": "fyi informational newsletter subscription optional",
}


def _ensure_reference_embeddings():
    """Generate reference embeddings for categories and priorities (one-time)."""
    global _category_embeddings, _priority_embeddings

    if not _category_embeddings:
        log.info("Generating reference category embeddings...")
        for cat in CATEGORIES:
            _category_embeddings[cat] = generate_embedding(cat)

    if not _priority_embeddings:
        log.info("Generating reference priority embeddings...")
        for level, desc in PRIORITY_DESCRIPTIONS.items():
            _priority_embeddings[level] = generate_embedding(desc)


def classify_email(subject: str, body: str) -> str:
    """
    Classify email category using embedding cosine similarity.
    Returns the best-matching category label.
    """
    _ensure_reference_embeddings()

    # Combine subject + first 500 chars of body for classification
    text = f"Subject: {subject}\n{body[:500]}"
    email_embedding = generate_embedding(text)

    best_category = "Other"
    best_score = -1.0

    for cat, ref_embedding in _category_embeddings.items():
        score = cosine_similarity(email_embedding, ref_embedding)
        if score > best_score:
            best_score = score
            best_category = cat

    log.info(f"Classified as '{best_category}' (score: {best_score:.3f})", extra={
        "email_id": subject[:50],
    })
    return best_category


def detect_priority(subject: str, body: str) -> str:
    """
    Detect email priority using embedding cosine similarity.
    Returns 'High', 'Medium', or 'Low'.
    """
    _ensure_reference_embeddings()

    text = f"Subject: {subject}\n{body[:500]}"
    email_embedding = generate_embedding(text)

    best_priority = "Medium"
    best_score = -1.0

    for level, ref_embedding in _priority_embeddings.items():
        score = cosine_similarity(email_embedding, ref_embedding)
        if score > best_score:
            best_score = score
            best_priority = level

    log.info(f"Priority detected: {best_priority} (score: {best_score:.3f})")
    return best_priority


def classify_and_prioritize(subject: str, body: str) -> dict:
    """Run both classification and priority detection in one call."""
    return {
        "category": classify_email(subject, body),
        "priority": detect_priority(subject, body),
    }
