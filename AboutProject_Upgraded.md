# About Project — Upgraded (SaaS Architecture)

## 1. Project Overview
**ReplyIQ** is a production-grade, multi-tenant, AI-powered email assistant SaaS. It connects to Gmail and Zoho Mail, automatically categorizes incoming emails, generates summaries, and produces high-quality reply drafts using a multi-agent AI pipeline. The system is designed for fault-tolerant, async processing with thread-aware intelligence and personalized AI behavior.

## 2. Tech Stack
- **Frontend**: React 19, Vite 7, Tailwind CSS 4, Lucide React, Axios
- **Backend**: FastAPI, Python 3.10+, Celery (Redis broker), APScheduler (fallback)
- **Database**: PostgreSQL + pgvector (semantic vector search)
- **AI/ML**:
  - Gemini 2.0 Flash Lite — reply generation + summarization
  - sentence-transformers (all-MiniLM-L6-v2) — local embeddings (zero cost)
  - HuggingFace (Qwen2.5-7B-Instruct) — fallback reply generation
- **Infrastructure**: Redis (task queue broker), Prometheus (metrics)
- **Security**: JWT, bcrypt, Fernet encryption

## 3. System Architecture

### High-Level Flow
```
Email Arrives → Webhook (Gmail Pub/Sub / Zoho) → Celery Queue
    → Idempotency Check → AI Router Pipeline:
        Agent 1: Classifier (Embedding-based)
        Agent 2: Summarizer (Gemini / HF)
        Agent 3: Context Builder (KB + FAQ + Thread + History)
        Agent 4: Reply Generator (Gemini → HF → Template)
        Agent 5: Validator (Toxicity, PII, Hallucination, Tone)
    → Store Results → Auto-Reply (if rules match)
```

### Processing Paths
| Path | Trigger | Action |
|------|---------|--------|
| **PATH A** | FAQ semantic match > 0.80 | Direct template reply (skip LLM) |
| **PATH B** | Business email | Summarize → Context → Reply → Validate |
| **PATH C** | Newsletter / Promotion / Notification | Summary only, no draft |

### Directory Structure
```
backend/
├── agents/                    # Multi-agent AI pipeline
│   ├── classifier.py          # Agent 1: Embedding-based classification
│   ├── summarizer.py          # Agent 2: Gemini/HF summarization
│   ├── context_builder.py     # Agent 3: KB + FAQ + Thread context
│   ├── reply_generator.py     # Agent 4: Thread-aware reply generation
│   ├── validator.py           # Agent 5: Quality validation
│   ├── thread_manager.py      # Thread intelligence
│   └── personalization.py     # Cold-start + learned preferences
├── ai_router.py               # Central pipeline orchestrator
├── ai_services/               # Legacy AI services (preserved)
├── celery_app.py              # Celery + Redis configuration
├── database/connection.py     # DB + pgvector setup
├── embeddings/                # Sentence-transformers service
├── email_services/            # Gmail / Zoho providers + monitor
├── models/                    # SQLAlchemy models (13 tables)
├── monitoring/                # Structured logger + Prometheus
├── queue_worker/              # Celery task definitions
├── routes/                    # API endpoints + webhooks
└── utils/                     # Security + rate limiter
```

## 4. Multi-Agent Pipeline

| Agent | Purpose | Technology | Cost |
|-------|---------|-----------|------|
| **Classifier** | Category + Priority detection | Local embeddings (cosine similarity) | Free |
| **Summarizer** | Concise email summaries | Gemini Flash → HF fallback | API |
| **Context Builder** | Assembles KB + FAQ + Thread + History | pgvector semantic search | Free |
| **Reply Generator** | 3 reply variants (short/friendly/detailed) | Gemini → HF → Template | API |
| **Validator** | Toxicity, PII, Hallucination, Tone checks | Regex + embeddings | Free |

## 5. Thread Intelligence
- Stores `thread_id` for each email
- Retrieves last 5 messages in a conversation thread
- Maintains `last_context_summary` in `email_threads` table
- Detects intent evolution: `new_conversation`, `follow_up_with_new_topics`, `escalation`
- Thread context is injected into the LLM prompt for continuity

## 6. Async Workflow (Celery + Redis)
1. **Webhook** receives push notification (Gmail Pub/Sub or Zoho)
2. **Idempotency check** against `processed_emails` table
3. **Task enqueued** to Celery via Redis broker
4. **Worker processes** through the 5-agent pipeline
5. **Budget guard** checks per-user daily quotas before LLM calls
6. **Auto-reply rules** evaluated post-generation
7. **Metrics recorded** (latency, call counts, errors)

### Reliability
- Max 3 retries with exponential backoff
- Dead Letter Queue (DLQ) for failed tasks
- Periodic cleanup of stale records (hourly)
- `task_acks_late=True` — tasks re-queued if worker crashes

## 7. Cold Start Strategy
| Condition | Behavior |
|-----------|----------|
| New user, no history | Industry presets (tech, healthcare, ecommerce, etc.) |
| New user, with KB | Use provided tone + signature |
| Warm user (5+ replies) | Learn preferred style from `reply_history` |
| High edit rate (>50%) | More careful, conservative tone |

## 8. Idempotency System
- Every processed email is recorded in `processed_emails` table
- Composite key: `provider_email_id + user_id`
- Checked **before** any processing begins
- Prevents duplicates from webhook retries and queue replays

## 9. Database Design (13 Tables)
| Table | Purpose |
|-------|---------|
| `users` | Identity, encrypted API keys, industry, quotas |
| `email_accounts` | OAuth credentials (Gmail/Zoho) |
| `emails` | Full email data + AI metadata |
| `email_threads` | Thread context summaries |
| `email_embeddings` | pgvector embeddings for emails |
| `faq_embeddings` | pgvector embeddings for FAQs |
| `knowledge_base` | Company info, tone, writing examples |
| `faqs` | Question → answer mappings |
| `priority_keywords` | User-defined priority triggers |
| `auto_reply_rules` | Text triggers for auto-send |
| `reply_history` | User editing patterns for personalization |
| `processed_emails` | Idempotency guard |
| `api_usage` | Per-user daily API quota tracking |

## 10. Rate Limiting & Cost Control
- Per-user daily limits: 50 Gemini calls, 200 HF calls (configurable)
- Budget guard runs **before** every LLM call
- Usage tracked in `api_usage` table (calls + tokens per day)
- `GET /api/users/me/ai-keys` returns remaining quota

## 11. Observability
- **Structured Logging**: JSON format with contextual fields (`user_id`, `email_id`, `latency_ms`)
- **Prometheus Metrics**: `GET /metrics`
  - `replyiq_emails_processed_total` (by user, path)
  - `replyiq_ai_calls_total` (by service, status)
  - `replyiq_ai_call_latency_seconds` (histogram)
  - `replyiq_email_processing_latency_seconds` (histogram)
  - `replyiq_queue_depth` (gauge)

## 12. Setup & Installation

### Prerequisites
- Python 3.10+, Node.js 18+, PostgreSQL (with pgvector), Redis (Docker)

### Backend
```bash
cd backend
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
# Edit .env from .env.example
uvicorn main:app --reload --port 8000
```

### Redis (Docker)
```bash
docker run -d --name redis -p 6379:6379 redis:latest
```

### Celery Worker
```bash
cd backend
celery -A celery_app worker --loglevel=info -Q emails,embeddings,maintenance
```

### Frontend
```bash
cd frontend
npm install && npm run dev
```

## 13. Environment Variables
| Variable | Purpose |
|----------|---------|
| `DATABASE_URL` | PostgreSQL connection string |
| `GEMINI_API_KEY` | Google AI Studio key (global fallback) |
| `HUGGINGFACE_API_KEY` | HuggingFace token (global fallback) |
| `JWT_SECRET_KEY` | Token signing secret |
| `FRONTEND_URL` | CORS origin |
| `BACKEND_URL` | OAuth redirect base |
| `REDIS_URL` | Redis broker for Celery |
| `USE_POLLING_FALLBACK` | `true` to enable polling mode |

## 14. Key Highlights
- **Zero-cost classification**: Embedding-based classifier replaces HF API calls
- **Thread-aware replies**: AI considers full conversation context
- **3-path routing**: Maximizes efficiency by skipping LLM for FAQs and newsletters
- **Fault-tolerant**: Celery retries + DLQ + idempotency
- **Multi-tenant ready**: All tables have `user_id`, strict isolation, per-user quotas

## 15. Limitations
- Gmail Push requires a publicly accessible URL (use ngrok for dev)
- pgvector extension must be manually installed in PostgreSQL
- Embedding model (~80MB) downloads on first run
- Rate limits are per-day; no per-minute throttling yet

## 16. Future Improvements
- Attachment analysis via Gemini Pro Vision
- Real-time WebSocket notifications for processed emails
- Multi-user team inboxes with role-based access
- A/B testing framework for reply quality optimization
- Fine-tuned embedding model on company-specific email corpus
