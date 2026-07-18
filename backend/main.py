import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv
import time

load_dotenv()
print(f"[Main] Env Loaded. Gemini Key: {bool(os.getenv('GEMINI_API_KEY'))}, HF Key: {bool(os.getenv('HUGGINGFACE_API_KEY'))}", flush=True)

from database.connection import init_db
from routes.auth_routes import router as auth_router
from routes.email_routes import router as email_router
from routes.integration_routes import router as integration_router
from routes.knowledge_routes import router as knowledge_router
from routes.system_routes import router as system_router
from routes.user_routes import router as user_router
from routes.webhook_routes import router as webhook_router
from monitoring.metrics import router as metrics_router
from email_services.email_monitor import run_email_monitor

scheduler = BackgroundScheduler()

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")
USE_POLLING_FALLBACK = os.getenv("USE_POLLING_FALLBACK", "false").lower() == "true"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("[ReplyIQ] Initializing database...")
    init_db()
    if USE_POLLING_FALLBACK:
        scheduler.add_job(run_email_monitor, "interval", seconds=120, id="email_monitor", max_instances=1)
        scheduler.start()
        print("[ReplyIQ] Backend ready (polling fallback ENABLED)")
    else:
        print("[ReplyIQ] Backend ready (webhook mode — polling disabled)")
        print("[ReplyIQ] Start Celery worker: celery -A celery_app worker --loglevel=info")
    yield
    # Shutdown
    if USE_POLLING_FALLBACK:
        scheduler.shutdown()
    print("[ReplyIQ] Backend shutdown complete")


app = FastAPI(
    title="ReplyIQ API",
    description="AI-Powered Email Reply Assistant",
    version="1.0.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    print(f"[API] {request.method} {request.url.path} - {response.status_code} ({process_time:.2f}ms)", flush=True)
    return response

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        FRONTEND_URL, 
        "http://localhost:3000", 
        "http://localhost:3001", 
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://127.0.0.1:3002"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth_router)
app.include_router(email_router)
app.include_router(integration_router)
app.include_router(knowledge_router)
app.include_router(system_router, prefix="/api/system", tags=["System"])
app.include_router(user_router)
app.include_router(webhook_router)
app.include_router(metrics_router)


@app.get("/")
def root():
    return {
        "app": "ReplyIQ API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
