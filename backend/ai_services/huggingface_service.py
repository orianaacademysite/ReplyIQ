import os
import json
import httpx
import asyncio
import ai_services.reply_utils as reply_utils
from config.models import HF_MODEL

HF_API_URL = "https://router.huggingface.co/hf-inference/models"
HF_CHAT_API_URL = "https://router.huggingface.co/v1/chat/completions"

# Recommended models for Chat Completions
DEFAULT_HF_CHAT_MODEL = HF_MODEL

# Categories for email classification
EMAIL_CATEGORIES = [
    "Client Request",
    "Support Email",
    "Partnership Request",
    "Promotion",
    "Newsletter",
    "Notification",
    "Personal",
    "Other",
]

PRIORITY_LABELS = ["High", "Medium", "Low"]


async def query_hf(url: str, payload: dict, api_key: str, retries: int = 3) -> dict:
    """Query HuggingFace with retry logic for cold starts and specific API key."""
    if not api_key:
        print("[HF] WARNING: Missing API Key for request")
        return {}
        
    headers = {"Authorization": f"Bearer {api_key}"}
    for i in range(retries):
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, headers=headers, json=payload)
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 503: # Service Unavailable / Loading
                    wait_time = response.json().get("estimated_time", 10)
                    print(f"[HF] Model loading... waiting {wait_time}s")
                    await asyncio.sleep(min(wait_time, 20)) # Cap wait at 20s
                    continue
                else:
                    print(f"[HF] Error: {response.status_code} - {response.text}")
                    return {"error": f"HTTP {response.status_code}", "detail": response.text}
        except Exception as e:
            print(f"[HF] Request error: {e}")
            await asyncio.sleep(2)
    return {}


async def classify_email(subject: str, body: str, api_key: str) -> str:
    """Classify email using HuggingFace zero-shot classification."""
    text = f"Subject: {subject}\n\n{body[:500]}"
    print(f"[HF] Classifying email: {subject}")
    
    result = await query_hf(
        f"{HF_API_URL}/facebook/bart-large-mnli",
        {"inputs": text, "parameters": {"candidate_labels": EMAIL_CATEGORIES}},
        api_key
    )
    
    if result and "labels" in result:
        label = result["labels"][0]
        print(f"[HF] Category detected: {label}")
        return label
    return "Other"


async def detect_priority(subject: str, body: str, api_key: str) -> str:
    """Detect email priority using HuggingFace zero-shot classification."""
    text = f"Subject: {subject}\n\n{body[:500]}"
    print(f"[HF] Detecting priority for: {subject}")
    
    result = await query_hf(
        f"{HF_API_URL}/facebook/bart-large-mnli",
        {
            "inputs": text,
            "parameters": {
                "candidate_labels": [
                    "urgent high priority",
                    "normal medium priority",
                    "low priority not important",
                ]
            }
        },
        api_key
    )
    
    if result and "labels" in result and result["labels"]:
        top = result["labels"][0]
        priority = "Medium"
        if "high" in top.lower():
            priority = "High"
        elif "medium" in top.lower() or "normal" in top.lower():
            priority = "Medium"
        else:
            priority = "Low"
        print(f"[HF] Priority detected: {priority}")
        return priority
    return "Medium"


async def summarize_email(body: str, api_key: str) -> str:
    """Summarize email using HuggingFace summarization model."""
    if not body or len(body.strip()) < 50:
        return body.strip() if body else ""

    print(f"[HF] Summarizing email body (length: {len(body)})")
    
    # Optimization: philschmid/bart-large-cnn-samsum is fine-tuned on dialogue/email
    # data and produces more context-aware, concise summaries than the base CNN model.
    result = await query_hf(
        f"{HF_API_URL}/philschmid/bart-large-cnn-samsum",
        {
            "inputs": body[:1024],
            "parameters": {
                "max_length": 80,
                "min_length": 20,
                "do_sample": False,
            }
        },
        api_key
    )
    
    if isinstance(result, list) and result:
        summary = result[0].get("summary_text", "").strip()
        if summary:
            print(f"[HF] Summary generated: {summary[:100]}...")
            return summary
    
    # Fallback: Return a concise body snippet
    print("[HF] Summary API failed. Using body snippet.")
    return body[:150] + "..." if len(body) > 150 else body
    
    # Meaningful fallback
    return body[:150].strip().replace("\n", " ") + "..."


async def process_email_lightweight(subject: str, body: str, api_key: str) -> dict:
    """Process email with all HuggingFace tasks: classify, prioritize, summarize."""
    # Run tasks sequentially to avoid hitting rate limits simultaneously
    category = await classify_email(subject, body, api_key)
    priority = await detect_priority(subject, body, api_key)
    summary = await summarize_email(body, api_key)

    return {
        "category": category,
        "priority": priority,
        "summary": summary,
        "ai_service": "huggingface",
    }

async def generate_reply_hf(
    email_subject: str,
    email_body: str,
    sender_name: str = "the sender",
    knowledge_context: str = "",
    faq_context: str = "",
    signature: str = "",
    current_date: str = "",
    user_api_key: str = ""
) -> dict:
    """Fallback reply generation using Hugging Face Chat Completions API."""
    if not user_api_key:
        print("[HF] No API key provided for reply generation.")
        return {}

    print(f"[HF] Generating reply using {DEFAULT_HF_CHAT_MODEL} for: {email_subject}")
    
    context_str = ""
    if knowledge_context:
        context_str += f"Company Context: {knowledge_context}\n"
    if faq_context:
        context_str += f"Relevant FAQ Answer (Priority): {faq_context}\n"
    if current_date:
        context_str += f"Current Date: {current_date}\n"
        
    system_prompt = f"""You are an elite, professional AI Executive Assistant. 
Follow these rules strictly:
1. Generate exactly ONE helpful, polite, and professionally formatted neutral reply.
2. ABSOLUTELY PROHIBITED: Do not use phrases like "I appreciate your prompt email", "Thank you for the quick response", or "I hope this finds you well". 
3. Start directly with the answer or a brief polite greeting.
4. Use DOUBLE newlines between paragraphs for clear formatting.
5. Replace '{{date}}' placeholders with the relative date or today's date ({current_date if current_date else "today"}).
6. STRICT RULE - NO SIGNATURES: DO NOT include any signatures, closings (like 'Regards,' or 'Best,'), or your name. I will add the signature myself. End the reply immediately after the last sentence.
7. IF AN FAQ ANSWER IS PROVIDED, USE IT VERBATIM. DO NOT REPHRASE OR SUMMARIZE IT.
8. Output MUST be ONLY a JSON object with a single key: "neutral_reply". No markdown markers like ```json."""
    user_prompt = f"""Incoming Email from {sender_name}:
Subject: {email_subject}
Body: {email_body[:2000]}

{context_str}"""

    payload = {
        "model": DEFAULT_HF_CHAT_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "max_tokens": 500,
        "temperature": 0.7
    }

    headers = {"Authorization": f"Bearer {user_api_key}", "Content-Type": "application/json"}
    
    try:
        async with httpx.AsyncClient(timeout=45.0) as client:
            response = await client.post(HF_CHAT_API_URL, headers=headers, json=payload)
            if response.status_code == 200:
                result = response.json()
                text = result['choices'][0]['message']['content'].strip()
                
                # Strip potential markdown code blocks
                if "```json" in text:
                    text = text.split("```json")[1].split("```")[0].strip()
                elif "```" in text:
                    text = text.split("```")[1].split("```")[0].strip()
                
                print(f"[HF] Raw reply text: {text[:100]}...")
                
                try:
                    data = json.loads(text)
                    neutral = data.get("neutral_reply", "").strip()
                except json.JSONDecodeError:
                    # Try manual extraction if JSON parsing fails
                    print("[HF] JSON parsing failed, trying simple extraction")
                    neutral = ""
                    patterns = ['"neutral_reply":', "'neutral_reply':", "neutral_reply:"]
                    for p in patterns:
                        start = text.find(p)
                        if start != -1:
                            content_start = start + len(p)
                            # Simple heuristic: end at next Likely JSON field or end of string
                            field_text = text[content_start:].strip('", \t\n\r{}[]')
                            neutral = field_text.replace("\\n", "\n")
                            break
                    
                    if not neutral and len(text) > 50 and not text.startswith("{"):
                        neutral = text

                if neutral:
                    print(f"[HF] Successfully extracted neutral reply. Deriving variants locally.")
                    variants = reply_utils.build_style_variants(neutral, sender_name, email_subject)
                    variants["ai_service"] = "huggingface"
                    return variants

            else:
                print(f"[HF] API Error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"[HF] Critical error in generate_reply_hf: {e}")
            
    # Fallback if HF fails
    print("[HF] Falling back to local template.")
    fallback_sig = (f"\n\n{signature}" if signature else "\n\nBest regards")
    return {
        "short_reply": f"Thank you for your email. We will get back to you soon.\n\n{signature if signature else 'Best regards'}",
        "friendly_reply": f"Hi {sender_name},\n\nThank you for reaching out about '{email_subject}'. We have received your message and will review it shortly.\n\n{signature if signature else 'Best regards'}",
        "detailed_reply": f"Dear {sender_name},\n\nThank you for your email regarding '{email_subject}'. We appreciate you contacting us. Our team is currently reviewing your message and will provide a detailed response as soon as possible.\n\n{signature if signature else 'Best regards'}",
        "ai_service": "local_template"
    }
