"""
Single source of truth for all AI model identifiers used across ReplyIQ.
Import from here instead of hardcoding model strings.
"""

# Primary LLM — Google Gemini
GEMINI_MODEL = "gemini-2.0-flash-lite"

# Fallback LLM — HuggingFace Chat Completions
HF_MODEL = "Qwen/Qwen2.5-7B-Instruct"

# Local embedding model — sentence-transformers (zero-cost, runs locally)
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Display names for UI / logs
GEMINI_DISPLAY_NAME = "Gemini 2.0 Flash Lite"
HF_DISPLAY_NAME = "Qwen2.5-7B-Instruct"
EMBEDDING_DISPLAY_NAME = "all-MiniLM-L6-v2"
