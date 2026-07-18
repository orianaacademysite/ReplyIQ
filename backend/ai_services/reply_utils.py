"""
Utility functions to derive style variants from a single neutral AI reply.
"""

def make_short(reply: str) -> str:
    """Shorten a reply to its first 1-2 sentences while preserving structure."""
    if not reply:
        return ""
    # Split by newline first to preserve greeting if it's already there
    lines = reply.split("\n")
    first_block = lines[0] if lines else ""
    
    # If first block is short (like a greeting), keep it and add first sentence of next block
    if len(first_block.split()) < 5 and len(lines) > 1:
        # Find first non-empty line after greeting
        next_line = ""
        for line in lines[1:]:
            if line.strip():
                next_line = line
                break
        
        if next_line:
            sentences = next_line.split(". ")
            return first_block + "\n\n" + sentences[0] + "."
        return first_block
    
    sentences = reply.replace("\n", " ").split(". ")
    short = ". ".join(sentences[:2]).strip()
    if short and not short.endswith("."):
        short += "."
    return short or reply


def make_friendly(reply: str, sender_name: str = "there") -> str:
    """Wrap the neutral reply with a friendly greeting and tone."""
    name = sender_name.split()[0] if sender_name and sender_name != "the sender" else "there"
    # Ensure we don't double greet if already present
    if reply.lower().startswith("hi ") or reply.lower().startswith("hello "):
        return reply
    return f"Hi {name},\n\n{reply}"


def make_detailed(reply: str, sender_name: str = "the sender", subject: str = "") -> str:
    """Expand the neutral reply with a formal opening and closing."""
    name = sender_name if sender_name else "the sender"
    subject_line = f" regarding '{subject}'" if subject else ""
    
    # Ensure we don't double greet
    body = reply
    if body.lower().startswith("hi ") or body.lower().startswith("hello "):
        parts = body.split("\n\n", 1)
        body = parts[1] if len(parts) > 1 else body
    elif body.lower().startswith("dear "):
        return body

    return (
        f"Dear {name},\n\n"
        f"Thank you for your email{subject_line}.\n\n"
        f"{body}\n\n"
        f"Please let me know if you have any further questions or require additional information."
    )


def build_style_variants(neutral_reply: str, sender_name: str, subject: str) -> dict:
    """
    Optimization: Generate 3 style variants locally from a single AI reply.
    """
    return {
        "short_reply": make_short(neutral_reply),
        "friendly_reply": make_friendly(neutral_reply, sender_name),
        "detailed_reply": make_detailed(neutral_reply, sender_name, subject),
    }
