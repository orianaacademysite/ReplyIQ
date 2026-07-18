"""
Agent 5: Validator — Post-generation quality checks.
Validates: toxicity, hallucination grounding, tone consistency, PII detection.
Returns a confidence score (0.0 – 1.0).
"""
import re
from embeddings.embedding_service import generate_embedding, cosine_similarity
from monitoring.logger import get_logger

log = get_logger("validator")

# ── Toxicity Indicators ──
TOXIC_PATTERNS = [
    r"\b(stupid|idiot|dumb|shut\s*up|loser|pathetic|worthless)\b",
    r"\b(hate\s+you|go\s+away|leave\s+me\s+alone)\b",
    r"\b(damn|crap|hell|wtf|bs)\b",
]

# ── PII Patterns ──
PII_PATTERNS = {
    "credit_card": r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",
    "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
    "phone": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
    "email_address": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
}

# ── Hallucination Anchors ──
# Words that should only appear if they exist in the KB or email context
HALLUCINATION_TRIGGERS = [
    "confirm", "guarantee", "promise", "absolutely",
    "discount", "free", "refund", "delivery",
]


def validate_reply(reply_text: str, context: dict = None) -> dict:
    """
    Run all validation checks on a generated reply.
    Returns: {
        "confidence": float (0.0 - 1.0),
        "issues": list of issue descriptions,
        "passed": bool,
    }
    """
    if context is None:
        context = {}

    issues = []
    confidence = 1.0

    if not reply_text or len(reply_text.strip()) < 10:
        return {"confidence": 0.0, "issues": ["Reply is empty or too short"], "passed": False}

    # ── 1. Toxicity Check ──
    toxicity_score = _check_toxicity(reply_text)
    if toxicity_score > 0:
        confidence -= toxicity_score * 0.3
        issues.append(f"Potential toxic language detected (severity: {toxicity_score})")

    # ── 2. PII Detection ──
    pii_found = _check_pii(reply_text)
    if pii_found:
        confidence -= 0.2 * len(pii_found)
        issues.append(f"Potential PII detected: {', '.join(pii_found)}")

    # ── 3. Hallucination Check ──
    hallucination_score = _check_hallucination(reply_text, context)
    if hallucination_score > 0:
        confidence -= hallucination_score * 0.2
        issues.append(f"Possible ungrounded claims (score: {hallucination_score:.2f})")

    # ── 4. Tone Consistency ──
    expected_tone = context.get("tone", "Professional and friendly")
    tone_score = _check_tone(reply_text, expected_tone)
    if tone_score < 0.5:
        confidence -= 0.15
        issues.append(f"Tone mismatch with expected '{expected_tone}' (score: {tone_score:.2f})")

    # ── 5. Length Check ──
    if len(reply_text) > 2000:
        confidence -= 0.1
        issues.append("Reply is excessively long (>2000 chars)")

    # Clamp confidence
    confidence = max(0.0, min(1.0, confidence))
    passed = confidence >= 0.5 and not any("PII" in i for i in issues)

    log.info(f"Validation: confidence={confidence:.2f}, issues={len(issues)}, passed={passed}")
    return {
        "confidence": round(confidence, 3),
        "issues": issues,
        "passed": passed,
    }


def _check_toxicity(text: str) -> int:
    """Count toxic pattern matches. Returns count (0 = clean)."""
    text_lower = text.lower()
    count = 0
    for pattern in TOXIC_PATTERNS:
        if re.search(pattern, text_lower):
            count += 1
    return count


def _check_pii(text: str) -> list[str]:
    """Detect PII types present in text."""
    found = []
    for pii_type, pattern in PII_PATTERNS.items():
        if re.search(pattern, text):
            found.append(pii_type)
    return found


def _check_hallucination(reply: str, context: dict) -> float:
    """
    Check if reply contains claims not grounded in the context.
    Returns a score (0.0 = grounded, 1.0 = highly ungrounded).
    """
    kb_context = context.get("knowledge_context", "")
    faq_match = context.get("faq_match")
    faq_text = faq_match.get("answer", "") if faq_match else ""
    grounding_text = f"{kb_context} {faq_text}".lower()

    if not grounding_text.strip():
        return 0.0  # No context to ground against

    ungrounded_count = 0
    for trigger in HALLUCINATION_TRIGGERS:
        if trigger in reply.lower() and trigger not in grounding_text:
            ungrounded_count += 1

    # Normalize: 3+ triggers = high hallucination risk
    return min(1.0, ungrounded_count / 3.0)


def _check_tone(reply: str, expected_tone: str) -> float:
    """
    Check tone consistency using embedding similarity.
    Returns similarity score (0.0 - 1.0).
    """
    try:
        reply_embedding = generate_embedding(reply[:500])
        tone_embedding = generate_embedding(f"This is a {expected_tone} email reply.")
        return cosine_similarity(reply_embedding, tone_embedding)
    except Exception:
        return 0.7  # Default to acceptable if embedding fails
