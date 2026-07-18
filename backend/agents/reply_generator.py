"""
Agent 4: Reply Generator — Thread-aware reply generation with Gemini → HF → template fallback.
Generates short / friendly / detailed variants from a single neutral reply.
"""
import json
import time
import google.generativeai as genai
from agents.context_builder import format_thread_for_prompt
from ai_services.reply_utils import build_style_variants
from monitoring.logger import get_logger
from monitoring.metrics import ai_calls_total, ai_call_latency_seconds

log = get_logger("reply_generator")


async def generate_reply(email_subject: str, email_body: str,
                         sender_name: str = "the sender",
                         context: dict = None,
                         gemini_api_key: str = "",
                         hf_api_key: str = "",
                         user_id: int = None) -> dict:
    """
    Generate 3 reply variants (short, friendly, detailed).
    Thread-aware: includes conversation history in the prompt.
    Fallback chain: Gemini → HuggingFace → Local Template.
    """
    if context is None:
        context = {}

    knowledge_context = context.get("knowledge_context", "")
    faq_match = context.get("faq_match")
    thread_history = context.get("thread_history", [])
    signature = context.get("signature", "")
    tone = context.get("tone", "Professional and friendly")
    past_style = context.get("past_reply_style")

    # ── FAQ Direct Match (skip LLM entirely) ──
    if faq_match and faq_match.get("similarity", 0) > 0.80:
        log.info(f"High-confidence FAQ match ({faq_match['similarity']:.2f}). Using template directly.")
        friendly_body = f"Hi {sender_name.split()[0] if sender_name != 'the sender' else 'there'},\n\n{faq_match['answer']}"
        if signature:
            friendly_body = f"{friendly_body}\n\n{signature}"

        return {
            "short_reply": friendly_body,
            "friendly_reply": friendly_body,
            "detailed_reply": friendly_body,
            "ai_service": "faq_template",
            "confidence": faq_match["similarity"],
        }

    # ── Build Prompt ──
    context_sections = []
    if knowledge_context:
        context_sections.append(f"COMPANY CONTEXT:\n{knowledge_context}")
    if faq_match:
        context_sections.append(
            f"RELEVANT FAQ (similarity: {faq_match['similarity']:.2f}):\n"
            f"Q: {faq_match['question']}\nA: {faq_match['answer']}"
        )

    thread_section = format_thread_for_prompt(thread_history)
    if thread_section:
        context_sections.append(thread_section)

    # Style hint from personalization
    style_hint = ""
    if past_style and past_style.get("preferred"):
        style_hint = f"\nSTYLE PREFERENCE: The user prefers {past_style['preferred']} replies."
        if past_style.get("edit_rate", 0) > 0.5:
            style_hint += " They frequently edit drafts, so be more careful with tone."

    context_block = "\n\n".join(context_sections)
    latest_body = email_body[:600] if email_body else ""

    prompt = f"""You are an elite, professional AI Executive Assistant.
Your goal is to write a direct, helpful, and professionally formatted email reply.

INSTRUCTIONS:
1. **Professionalism**: Avoid generic filler like "I appreciate your prompt email". Get straight to the point.
2. **Formatting**: Use clear paragraphs with DOUBLE newlines between them.
3. **Tone**: Match tone: {tone}.
4. **Thread awareness**: If conversation history is provided, maintain continuity. Don't repeat information already discussed.
5. **STRICT RULE - NO SIGNATURES**: DO NOT include any signatures or your name.

{context_block}
{style_hint}

INCOMING EMAIL:
Subject: {email_subject}
From: {sender_name}
Latest Message: {latest_body}

OUTPUT RULES:
- Return ONLY valid JSON with key "neutral_reply".
- Structure: Brief acknowledgement → core answer in 1-2 focused paragraphs.

Example:
{{
  "neutral_reply": "Thank you for reaching out.\\n\\nI have reviewed your request and the status is now updated."
}}"""

    # ── Try Gemini ──
    if gemini_api_key:
        try:
            start = time.time()
            genai.configure(api_key=gemini_api_key)
            model = genai.GenerativeModel(
                model_name="gemini-2.0-flash-lite",
                generation_config=genai.GenerationConfig(
                    max_output_tokens=150,
                    temperature=0.7,
                )
            )
            response = model.generate_content(prompt)
            text = response.text.strip()

            # Strip markdown fences
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()

            data = json.loads(text)
            neutral = data.get("neutral_reply", "").strip()

            if not neutral:
                raise ValueError("Empty neutral_reply from Gemini")

            latency = time.time() - start
            ai_calls_total.labels(service="gemini", status="success").inc()
            ai_call_latency_seconds.labels(service="gemini").observe(latency)

            # Append signature
            if signature:
                clean = neutral.rstrip()
                sig_start = signature.splitlines()[0] if signature.splitlines() else signature
                if sig_start.lower() in clean.lower():
                    idx = clean.lower().rfind(sig_start.lower())
                    clean = clean[:idx].rstrip()
                neutral = f"{clean}\n\n{signature}"

            variants = build_style_variants(neutral, sender_name, email_subject)
            variants["ai_service"] = "gemini"
            variants["confidence"] = 0.85
            log.info(f"Gemini reply generated ({latency:.2f}s)")
            return variants

        except Exception as e:
            ai_calls_total.labels(service="gemini", status="error").inc()
            log.warning(f"Gemini reply failed: {e}")

    # ── Try HuggingFace ──
    if hf_api_key:
        try:
            import httpx
            start = time.time()

            payload = {
                "model": "Qwen/Qwen2.5-7B-Instruct",
                "messages": [
                    {"role": "system", "content": f"You are a professional email assistant. Tone: {tone}. Return ONLY JSON with key 'neutral_reply'. No signatures."},
                    {"role": "user", "content": f"Reply to this email from {sender_name}:\nSubject: {email_subject}\nBody: {email_body[:2000]}\n\n{context_block}"}
                ],
                "max_tokens": 500,
                "temperature": 0.7,
            }

            async with httpx.AsyncClient(timeout=45.0) as client:
                response = await client.post(
                    "https://router.huggingface.co/v1/chat/completions",
                    headers={"Authorization": f"Bearer {hf_api_key}", "Content-Type": "application/json"},
                    json=payload,
                )
                if response.status_code == 200:
                    result = response.json()
                    text = result['choices'][0]['message']['content'].strip()

                    if "```json" in text:
                        text = text.split("```json")[1].split("```")[0].strip()
                    elif "```" in text:
                        text = text.split("```")[1].split("```")[0].strip()

                    try:
                        data = json.loads(text)
                        neutral = data.get("neutral_reply", "").strip()
                    except json.JSONDecodeError:
                        neutral = text if len(text) > 50 and not text.startswith("{") else ""

                    if neutral:
                        latency = time.time() - start
                        ai_calls_total.labels(service="huggingface", status="success").inc()
                        ai_call_latency_seconds.labels(service="huggingface").observe(latency)

                        if signature and signature not in neutral:
                            neutral = f"{neutral.rstrip()}\n\n{signature}"

                        variants = build_style_variants(neutral, sender_name, email_subject)
                        variants["ai_service"] = "huggingface"
                        variants["confidence"] = 0.70
                        log.info(f"HF reply generated ({latency:.2f}s)")
                        return variants

        except Exception as e:
            ai_calls_total.labels(service="huggingface", status="error").inc()
            log.warning(f"HF reply failed: {e}")

    # ── Local Template Fallback ──
    log.info("All APIs unavailable. Using local template.")
    ai_calls_total.labels(service="local_template", status="success").inc()
    sig_suffix = f"\n\n{signature}" if signature else "\n\nBest regards"
    name = sender_name.split()[0] if sender_name != "the sender" else "there"

    return {
        "short_reply": f"Thank you for your email regarding '{email_subject}'. I will get back to you shortly.{sig_suffix}",
        "friendly_reply": f"Hi {name},\n\nThank you for reaching out about '{email_subject}'. I have received your message and will review it shortly.{sig_suffix}",
        "detailed_reply": f"Dear {sender_name},\n\nThank you for your email regarding '{email_subject}'. I have received your message and will review all the details carefully. I will get back to you within the next business day.{sig_suffix}",
        "ai_service": "local_template",
        "confidence": 0.40,
    }
