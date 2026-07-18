"""
Agent 2: Summarizer — Generates concise summaries for long emails using Gemini Flash.
Only activates for emails > 500 characters to save API quota.
"""
import json
import google.generativeai as genai
from monitoring.logger import get_logger
from monitoring.metrics import ai_calls_total, ai_call_latency_seconds
import time

log = get_logger("summarizer")

SUMMARY_THRESHOLD = 500  # Only summarize emails longer than this


async def summarize_email(subject: str, body: str, gemini_api_key: str = "",
                          hf_api_key: str = "") -> str:
    """
    Generate a concise 1-2 sentence summary.
    Strategy: Gemini Flash first, HF fallback, then body snippet.
    """
    if not body or len(body.strip()) < SUMMARY_THRESHOLD:
        # Short emails don't need summarization
        return body.strip() if body else ""

    # Try Gemini first (fast, high quality)
    if gemini_api_key:
        try:
            start = time.time()
            genai.configure(api_key=gemini_api_key)
            model = genai.GenerativeModel(
                model_name="gemini-2.0-flash-lite",
                generation_config=genai.GenerationConfig(
                    max_output_tokens=60,
                    temperature=0.3,
                )
            )

            prompt = f"""Summarize this email in exactly 1-2 concise sentences. Return ONLY the summary text, nothing else.

Subject: {subject}
Body: {body[:1500]}"""

            response = model.generate_content(prompt)
            summary = response.text.strip()
            latency = time.time() - start

            ai_calls_total.labels(service="gemini", status="success").inc()
            ai_call_latency_seconds.labels(service="gemini").observe(latency)

            log.info(f"Gemini summary generated ({latency:.2f}s): {summary[:80]}...")
            return summary

        except Exception as e:
            ai_calls_total.labels(service="gemini", status="error").inc()
            log.warning(f"Gemini summarization failed: {e}")

    # Fallback: HuggingFace summarization
    if hf_api_key:
        try:
            import httpx
            start = time.time()
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    "https://router.huggingface.co/hf-inference/models/philschmid/bart-large-cnn-samsum",
                    headers={"Authorization": f"Bearer {hf_api_key}"},
                    json={
                        "inputs": body[:1024],
                        "parameters": {"max_length": 80, "min_length": 20, "do_sample": False}
                    }
                )
                if response.status_code == 200:
                    result = response.json()
                    if isinstance(result, list) and result:
                        summary = result[0].get("summary_text", "").strip()
                        latency = time.time() - start
                        ai_calls_total.labels(service="huggingface", status="success").inc()
                        ai_call_latency_seconds.labels(service="huggingface").observe(latency)
                        log.info(f"HF summary generated ({latency:.2f}s)")
                        return summary
        except Exception as e:
            ai_calls_total.labels(service="huggingface", status="error").inc()
            log.warning(f"HF summarization failed: {e}")

    # Fallback: body snippet
    log.info("Using body snippet as summary fallback")
    return body[:150].strip().replace("\n", " ") + "..."
