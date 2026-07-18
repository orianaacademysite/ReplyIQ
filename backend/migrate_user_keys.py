import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

def migrate():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("[Migration] ERROR: DATABASE_URL not found!")
        return

    print(f"[Migration] Connecting to database...")
    try:
        conn = psycopg.connect(db_url)
        cur = conn.cursor()

        print("[Migration] Adding API key columns to 'users' table...")
        cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS gemini_api_key_enc TEXT;")
        cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS huggingface_api_key_enc TEXT;")
        
        conn.commit()
        cur.close()
        conn.close()
        print("[Migration] Success: users table updated.")

    except Exception as e:
        print(f"[Migration] FAILED: {e}")

if __name__ == "__main__":
    migrate()
