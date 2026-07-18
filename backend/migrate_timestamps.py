import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

def migrate():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("DATABASE_URL not found")
        return

    try:
        conn = psycopg.connect(db_url)
        cur = conn.cursor()
        
        print("Adding timestamp columns to users table...")
        cur.execute("""
            ALTER TABLE users 
            ADD COLUMN IF NOT EXISTS gemini_key_updated_at TIMESTAMP WITH TIME ZONE,
            ADD COLUMN IF NOT EXISTS hf_key_updated_at TIMESTAMP WITH TIME ZONE;
        """)
        
        conn.commit()
        print("Migration successful: Added gemini_key_updated_at and hf_key_updated_at")
            
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error during migration: {e}")

if __name__ == "__main__":
    migrate()
