# About Project

## 1. Project Overview
**ReplyIQ** (AI-SuperIQ) is a premium, AI-powered email assistant designed to streamline inbox management. It connects to Gmail and Zoho Mail, automatically categorizing incoming emails, generating summaries, and producing high-quality reply drafts using state-of-the-art LLMs (Gemini and Hugging Face). The application is built for professionals who want to reclaim their time by automating repetitive email tasks while maintaining a personal touch.

## 2. Tech Stack
- **Frontend**: React (Vite), Tailwind CSS (v4), Lucide React (Icons), Axios (API Client).
- **Backend**: FastAPI (Python), Python-dotenv, SQLAlchemy (ORM), APScheduler (Background Monitor).
- **Database**: PostgreSQL (Structured storage for users, accounts, and emails).
- **AI/ML Integrations**:
  - **Gemini 2.0 Flash Lite**: Core engine for generating smart, context-aware email replies.
  - **Hugging Face (BART/Qwen)**: Used for zero-shot classification, prioritization, and concise summarization.
- **Other Tools**: JWT (Authentication), Fernet (Secure Token Encryption), bcrypt (Password Hashing).

## 3. Project Architecture
The project follows a modern decoupled architecture:
- **FastAPI Backend**: Handles API requests, background task scheduling (Email Monitor), and AI service orchestration.
- **React Frontend**: Provides a clean, responsive SPA (Single Page Application) for managing the inbox, knowledge base, and integrations.
- **Background Worker**: An integrated monitor service polls connected email accounts every 120 seconds to process new messages asynchronously.

### Folder Structure Breakdown
- `backend/`: FastAPI application.
  - `ai_services/`: Logic for Gemini and Hugging Face interactions.
  - `auth/`: Security, JWT, and user authentication.
  - `database/`: Connection setup and SQLAlchemy base.
  - `email_services/`: Providers (Gmail/Zoho) and the background Monitor.
  - `models/`: Database schema definitions.
  - `routes/`: API endpoint definitions (REST sub-modules).
- `frontend/`: React application.
  - `src/pages/`: Main views (Dashboard, Inbox, Knowledge Base).
  - `src/components/`: Reusable UI elements.
  - `src/services/`: API communication layer.
- `scripts/`: Utility scripts for database migrations and API testing.

## 4. Features & Modules
- **Smart Inbox**: A prioritized view of emails categorized by AI (e.g., Client Request, Support, Promotion).
- **AI-Powered Summaries**: Automatic one-sentence summaries generated for every incoming email.
- **Draft Generation**: 3 distinct reply options (Short, Friendly, Detailed) produced for every relevant business email.
- **Knowledge Base**: Allows users to provide company context, tone preferences, and custom Signatures to calibrate AI replies.
- **FAQ Management**: A specialized module to match incoming questions against pre-defined answers for 100% reliable responses.
- **Automated Rules**: High-priority keyword detection and auto-reply rules for instant responses to critical emails.
- **OAuth Integrations**: Secure "Connect with Gmail" and "Connect with Zoho" flows.

## 5. Workflow Explanation
1.  **Polling**: The `Email Monitor` polls connected accounts (Gmail/Zoho) using stored OAuth refresh tokens.
2.  **Ingestion**: New emails are fetched and parsed.
3.  **Hugging Face Processing**:
    - **Summarization**: BART generates a concise summary.
    - **Classification**: Zero-shot classification assigns a category (e.g., "Personal").
    - **Prioritization**: AI detects if the email is High/Medium/Low priority.
4.  **Knowledge Context**: The system builds a context string including the User's Knowledge Base and relevant FAQ matches.
5.  **Gemini Draft Generation**:
    - Gemini generates a "Neutral Reply" based on the email body and context.
    - **Optimization**: "Friendly" and "Detailed" variants are derived *locally* in Python to save API tokens.
6.  **Auto-Reply (Optional)**: If an `AutoReplyRule` matches, the draft is sent immediately.
7.  **Dashboard Update**: The processed email appears in the user's Inbox with all AI metadata and drafts ready for review.

## 6. API Design
Key endpoint groups:
- `/api/auth`: Signup, Login, Profile management.
- `/api/emails`: Inbox listing, Detail view, Manual draft refresh, Send reply.
- `/api/integrations`: OAuth 2.0 flow for Gmail and Zoho.
- `/api/knowledge`: CRUD operations for Company Info, FAQs, and Custom Rules.
- `/api/system`: Health checks and model status.

## 7. Database Design
- **users**: Stores identity and encrypted AI API keys.
- **email_accounts**: Stores OAuth credentials (encrypted) and provider info.
- **emails**: The primary table storing body, metadata (RFC IDs), and all AI-generated fields (summaries, categories, drafts).
- **knowledge_base**: User settings for tone, signature, and company bio.
- **faqs**: Question keywords and their corresponding answers.
- **priority_keywords**: User-defined triggers for priority escalation.
- **auto_reply_rules**: Text triggers for immediate automated responses.

## 8. AI Integration
- **Gemini**: Primary model is `gemini-2.0-flash-lite`. It is used for complex drafting.
- **Hugging Face**:
  - `facebook/bart-large-mnli`: Used for Zero-Shot Classification.
  - `philschmid/bart-large-cnn-samsum`: Fine-tuned for dialogue summarization.
  - `Qwen/Qwen2.5-7B-Instruct`: Fallback engine for reply generation.
- **Optimization**: The system uses a "Large Email Guard" to skip Gemini for very long emails (>4000 chars), saving quotas and preventing timeout.

## 9. Setup & Installation
1.  **Prerequisites**: Python 3.10+, Node.js 18+, PostgreSQL.
2.  **Backend**:
    - `cd backend`
    - `python -m venv venv` & activate.
    - `pip install -r requirements.txt`
    - Create `.env` from `.env.example`.
    - `uvicorn main:app --reload`
3.  **Frontend**:
    - `cd frontend`
    - `npm install`
    - `npm run dev`

## 10. Environment Variables
- `DATABASE_URL`: PostgreSQL connection string.
- `GEMINI_API_KEY`: Google AI Studio key.
- `HUGGINGFACE_API_KEY`: Hugging Face inference token.
- `JWT_SECRET_KEY`: Security salt for tokens.
- `FRONTEND_URL` / `BACKEND_URL`: CORS and OAuth redirect configurations.

## 11. Key Highlights
- **Hybrid AI Strategy**: Uses lightweight models for classification to keep latency low, and powerful models only for drafting.
- **Token Efficiency**: Derived styles and truncated body previews minimize LLM token consumption.
- **Privacy First**: Sensitive OAuth tokens and API keys are stored with Fernet encryption.
- **FAQ Matching**: Proprietary keyword matching ensures that common questions get consistent, predefined answers.

## 12. Limitations
- **Polling Frequency**: Currently set to 2 minutes; not real-time (Webhooks planned).
- **API Quotas**: Dependent on the user's personal Gemini/HF limits.
- **Attachment Support**: Currently processes text body only; attachments are not analyzed.

## 13. Future Improvements
- **Attachment Analysis**: Using Gemini Pro Vision for PDF/Image invoice processing.
- **Multi-Agent Flow**: Specialized agents for "Executive Sync" and "Calendar Management".
- **Mobile App**: React Native wrapper for mobile notifications and quick-approve drafts.
- **Collaborative Inbox**: Multi-user support for teams.
