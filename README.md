# ReplyIQ — AI-Powered Email Reply Assistant

ReplyIQ connects to Gmail and Zoho Mail, reads incoming emails, summarizes them using AI, categorizes them, and generates smart reply drafts — all locally on your machine.

**AI Stack:** Gemini 1.5 Flash (replies) + HuggingFace (classification & summarization)

---

## Quick Start

### Prerequisites
- **Node.js** ≥ 18
- **Python** ≥ 3.10
- **PostgreSQL** installed & running locally
- **Gemini API key** — [Get free key](https://aistudio.google.com/app/apikey)
- **HuggingFace API key** — [Get free key](https://huggingface.co/settings/tokens)

---

### 1. PostgreSQL Setup

Make sure PostgreSQL is running. The backend will auto-create the `replyiq_db` database on startup.

Default connection string:
```
postgresql://postgres:password@localhost:5432/replyiq_db
```

---

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
# Edit .env with your actual API keys and DB password
```

**`.env` file (edit these):**
```
GEMINI_API_KEY=your_gemini_api_key_here
HUGGINGFACE_API_KEY=your_huggingface_api_key_here
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/replyiq_db
JWT_SECRET_KEY=your_secure_secret
FRONTEND_URL=http://localhost:3000
```

**Start the backend:**
```bash
uvicorn main:app --reload --port 8000
```
Backend runs at: **http://localhost:8000** (API docs at `/docs`)

---

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```
Frontend runs at: **http://localhost:3000**

---

## Features

| Feature | Description |
|---------|-------------|
| Smart Inbox | AI-categorized and prioritized email view |
| AI Summaries | One-sentence email summaries via HuggingFace |
| Reply Generation | 3 reply options (short/friendly/detailed) via Gemini |
| Auto-Draft | Background draft generation for business emails |
| Knowledge Base | Customize AI with company info, tone, and FAQs |
| Gmail Integration | Connect via OAuth with your own Google credentials |
| Zoho Mail | Connect via OAuth with your own Zoho credentials |
| Email Monitor | Polls for new emails every 60 seconds |
| Batch Processing | Multiple emails processed in single API calls |

---

## Gmail OAuth Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Web Application)
5. Add redirect URI: `http://localhost:8000/api/integrations/gmail/callback`
6. Use the Client ID and Client Secret in the Integrations page

---

## Zoho Mail Setup

1. Go to [Zoho API Console](https://api-console.zoho.com/)
2. Create a Server-based Application
3. Add authorized redirect URI: `http://localhost:8000/api/integrations/zoho/callback`
4. Use the Client ID and Client Secret in the Integrations page

---

## Project Structure

```
AI-SuperIQ/
├── backend/
│   ├── main.py                  # FastAPI entry point
│   ├── auth/security.py         # JWT + bcrypt
│   ├── models/                  # SQLAlchemy models
│   ├── routes/                  # API endpoints
│   ├── ai_services/             # Gemini + HuggingFace
│   ├── email_services/          # Gmail + Zoho + Monitor
│   ├── database/connection.py   # DB setup + auto-create
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── src/
│   │   ├── pages/               # All page components
│   │   ├── components/          # Sidebar, Layout, etc.
│   │   ├── contexts/            # AuthContext
│   │   └── services/api.js      # Axios API client
│   ├── index.html
│   └── vite.config.js
└── README.md
```

---

## Security

- **JWT Authentication** with 7-day token expiry
- **bcrypt** password hashing
- **Fernet encryption** for stored OAuth credentials
- API keys stored only in backend `.env` (never exposed to frontend)
