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

        print("[Migration] Removing UNIQUE constraint from message_id...")
        # In PostgreSQL, we need to find the constraint name or just drop the unique index
        # This is a safe way to ensure message_id is no longer unique across the table
        cur.execute("""
            DO $$ 
            BEGIN 
                IF EXISTS (
                    SELECT 1 
                    FROM pg_constraint 
                    WHERE conname = 'emails_message_id_key'
                ) THEN 
                    ALTER TABLE emails DROP CONSTRAINT emails_message_id_key; 
                END IF; 
            END $$;
        """)
        
        # Also ensure we have an index for performance since we removed the unique index
        cur.execute("CREATE INDEX IF NOT EXISTS idx_emails_message_id ON emails(message_id);")
        
        conn.commit()
        cur.close()
        conn.close()
        print("[Migration] Success: message_id constraint relaxed.")

    except Exception as e:
        print(f"[Migration] FAILED: {e}")

if __name__ == "__main__":
    migrate()
