import os
import psycopg
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/replyiq_db")

# SQLAlchemy needs psycopg v3 driver specified
SQLALCHEMY_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://")

# Extract DB name for auto-creation
_db_name = DATABASE_URL.rsplit("/", 1)[-1]
_base_url = DATABASE_URL.rsplit("/", 1)[0]


def ensure_database_exists():
    """Auto-create the PostgreSQL database if it doesn't exist."""
    try:
        conn = psycopg.connect(f"{_base_url}/postgres", autocommit=True)
        cursor = conn.cursor()
        cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{_db_name}'")
        if not cursor.fetchone():
            cursor.execute(f'CREATE DATABASE "{_db_name}"')
            print(f"[DB] Created database '{_db_name}'")
        else:
            print(f"[DB] Database '{_db_name}' already exists")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"[DB] Warning: Could not auto-create database: {e}")
        print("[DB] Make sure PostgreSQL is running and credentials are correct.")


def ensure_pgvector_extension() -> bool:
    """Enable pgvector extension for semantic search."""
    try:
        conn = psycopg.connect(DATABASE_URL, autocommit=True)
        cursor = conn.cursor()
        cursor.execute("CREATE EXTENSION IF NOT EXISTS vector")
        print("[DB] pgvector extension enabled")
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print(f"[DB] Warning: Could not enable pgvector: {e}")
        print("[DB] Install pgvector in PostgreSQL to enable semantic search.")
        return False


# Configuration for better pool management
# pool_size: number of persistent connections
# max_overflow: number of temporary connections allowed beyond pool_size
# pool_pre_ping: test connection health before each check-out
engine = create_engine(
    SQLALCHEMY_URL, 
    echo=False,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True,
    pool_recycle=3600
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependency for FastAPI routes."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


_init_done = False

def init_db():
    """Create all tables."""
    global _init_done
    if _init_done:
        return
    
    print("[DB] Initializing database connection...", flush=True)
    # Original models
    from models import user, email_account, email, knowledge_base, priority_keyword, auto_reply_rule  # noqa
    # SaaS upgrade models (excluding pgvector for now)
    from models import email_thread, reply_history, processed_email, api_usage  # noqa

    ensure_database_exists()
    
    has_vector = ensure_pgvector_extension()
    if has_vector:
        from models import email_embedding, faq_embedding  # noqa
        
    try:
        Base.metadata.create_all(bind=engine)
        print("[DB] All tables created successfully (including SaaS upgrade tables)", flush=True)
        _init_done = True
    except Exception as e:
        print(f"[DB] Error creating tables: {e}", flush=True)
