# Project Information: ReplyIQ

## 1. Product Overview
**ReplyIQ** is a high-fidelity, AI-powered email assistant designed for modern professionals and businesses. It transforms traditional inbox management into an intelligent, automated workflow by leveraging state-of-the-art Large Language Models (LLMs) to categorize, summarize, and draft personalized email responses in real-time.

Built as a professional SaaS platform, ReplyIQ focuses on **productivity, consistency, and privacy**, allowing users to reclaim hours of their day while maintaining a high-quality personal touch in all communications.

---

## 2. Core Modules & System Architecture

ReplyIQ follows a decoupled, multi-agent architecture designed for scale and reliability:

### A. AI Router & Multi-Agent Pipeline
The "Brain" of the system, which orchestrates five specialized AI agents for every incoming email:
1.  **Agent 1: Classifier (The Gatekeeper)**: Uses local embeddings to instantly categorize emails (e.g., Support, Client Request, Promotion) and detect priority.
2.  **Agent 2: Summarizer (The Reader)**: Generates concise, one-sentence summaries using Gemini or Hugging Face.
3.  **Agent 3: Context Builder (The Researcher)**: Performs semantic search across the Knowledge Base, FAQs, and past conversation history using `pgvector`.
4.  **Agent 4: Reply Generator (The Writer)**: Produces 3 high-quality reply variants (Short, Friendly, Detailed) based on the email body and extracted context.
5.  **Agent 5: Validator (The Editor)**: Performs quality checks for tone consistency, toxicity, and hallucination before presenting results to the user.

### B. Email Synchronization Engine
- **Providers**: Seamless integration with **Gmail** and **Zoho Mail**.
- **Ingestion**: Dual-mode synchronization using **Webhooks** (Gmail Pub/Sub) for real-time updates and **Polling** (every 120s) as a fallback.
- **Security**: OAuth 2.0 with professional-grade Fernet encryption for all access tokens.

### C. Knowledge & Personalization Module
- **Knowledge Base (KB)**: Dynamic storage for company bio, service details, and brand voice.
- **FAQ Mapping**: Intelligent keyword and semantic matching to ensure common questions get 100% accurate, predefined answers.
- **Style Learning**: Learns the user's writing style from positive `reply_history` to calibrate future drafts automatically.

### D. Async Processing & Task Queue
- **Celery + Redis**: Handles heavy AI processing in the background, ensuring the UI remains snappy.
- **Idempotency Guard**: Prevents duplicate processing of emails from webhook retries.

---

## 3. Product Workflows

1.  **Ingestion Workflow**:
    - Email arrives → Webhook triggers → Celery Task enqueued → Idempotency check passed.
2.  **Intelligence Workflow**:
    - AI Pipeline runs (Classify → Summarize → Contextualize → Draft → Validate).
    - FAQ match detected? Use template. Business context found? Use LLM.
3.  **User Workflow**:
    - User opens Dashboard → Reviews prioritized Smart Inbox → Selects a pre-generated draft → One-click send or quick edit.
4.  **Auto-Reply Workflow**:
    - High-confidence FAQ matches or critical keyword triggers can bypass the human-in-the-loop and reply instantly based on user-defined rules.

---

## 4. Model Usage & Strategy

ReplyIQ employs a **Hybrid AI Strategy** to balance cost, latency, and quality:

| Model Layer | Technology | Purpose | Cost/Latency |
| :--- | :--- | :--- | :--- |
| **Primary LLM** | **Gemini 2.0 Flash Lite** | Core drafting, complex summarization, and intent detection. | High Quality / Mid Latency |
| **Fallback LLM** | **Hugging Face (Qwen 2.5)** | Redundant engine for reply generation during API outages. | Robustness / Mid Latency |
| **Local ML** | **sentence-transformers** | Embedding generation for classification and semantic search. | **Zero Cost / Ultra-Low Latency** |
| **Fallback NLP** | **Regex/Template Engines** | Emergency fallbacks for FAQ matches and connectivity loss. | High Speed / Deterministic |

---

## 5. Key Advantages

- **High-Fidelity UI**: Premium, modern interface with glassmorphism and interactive micro-animations (Framer Motion).
- **Thread Intelligence**: AI understands the *entire* conversation chain, not just the last email, ensuring contextually accurate follow-ups.
- **Privacy First**: Sensitive credentials never touch the AI models; all tokens and keys are encrypted at rest.
- **Semantic Search**: Unlike simple keyword match, `pgvector` ensures the AI finds the *meaning* of the answer in your KB.
- **Token Efficiency**: Derived styles and smart truncation minimize API consumption and cost.

---

## 6. Targeted Use Cases

- **Customer Support**: Automated FAQ resolution and fast-track routing for urgent tickets.
- **Sales Intelligence**: Immediate follow-ups to client inquiries with personalized product context.
- **Executive Assistance**: Daily briefing summaries and rapid-fire drafting for busy leaders.
- **Small Business Teams**: Unified inbox management with a consistent, shared brand voice.

---

## 7. Target Audience

- **SaaS Founders & Entrepreneurs**: Who need to stay responsive while building product.
- **Small to Mid-Sized Support Teams**: Seeking to scale their capacity without increasing headcount.
- **Busy Professionals**: Individuals handling 50+ emails daily who want to automate repetitive replies.
- **Customer Success Managers**: Who require consistent, professional, and personalized communication at scale.

---

## 8. UI/UX Design & Visual Identity

ReplyIQ features a **Premium, Modern, and Minimal** design system optimized for clarity and reduced cognitive load.

### A. Design Philosophy
- **Glassmorphism**: Extensive use of backdrop blurs and semi-transparent layers to create depth and a high-fidelity app feel.
- **Interactive Micro-animations**: Integrated **Framer Motion** for magnetic buttons, cursor-tracking glows, and staggered page transitions.
- **Elevation & Depth**: Multi-layered surfaces with soft, professional shadows (`shadow-premium`) and interactive "lift" effects on cards.

### B. Color Palette
The platform uses a carefully curated **Vibrant Blue** primary system paired with a high-contrast **Slate** grayscale for maximum readability.

| Category | Token Name | Hex Value | Usage |
| :--- | :--- | :--- | :--- |
| **Primary** | `primary-600` | `#2563eb` | Brand identity, primary actions, and highlights. |
| **Text** | `text-primary` | `#0f172a` | Headers and critical content (High contrast). |
| **Surface** | `surface` | `#ffffff` | Elevated cards and modals. |
| **Background** | `surface-secondary` | `#f8fafc` | Global app background. |
| **Success** | `success` | `#10b981` | Positive indicators and completed states. |
| **Danger** | `danger` | `#ef4444` | Errors, deletions, and high-priority alerts. |

### C. Typography
- **Core Font**: **Inter** (Variable typeface)
  - *Fallbacks*: system-ui, -apple-system, sans-serif.
- **Header Styles**: Bold (700) with tight letter-spacing (`-0.025em`) for a modern, tech-forward aesthetic.
- **Body Styles**: Standard weight (400/500) with optimized line height for long-form email reading.

### D. Layout & Radius
- **Border Radius**: Professional-grade rounded corners (Large: `12px`, Extra-Large: `16px`).
- **Responsive Grid**: Flex-based fluid layouts designed for seamless transitions between desktop and mobile views.

---

> [!TIP]
> The design maintains a "Privacy & Security" feel through the use of clean lines and subtle blue accents, reinforcing user trust in the AI's handling of their communications.
