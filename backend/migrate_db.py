import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/replyiq_db")

def migrate():
    print(f"Connecting to database: {DATABASE_URL}")
    try:
        # Connect to the specific database
        conn = psycopg.connect(DATABASE_URL, autocommit=True)
        cursor = conn.cursor()
        
        print("Checking/Adding 'ai_service' column to 'emails' table...")
        cursor.execute("ALTER TABLE emails ADD COLUMN IF NOT EXISTS ai_service VARCHAR(50);")
        
        print("Checking/Adding 'rfc_message_id' column to 'emails' table...")
        cursor.execute("ALTER TABLE emails ADD COLUMN IF NOT EXISTS rfc_message_id VARCHAR(500);")
        
        print("Migration complete!")
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Migration failed: {e}")

if __name__ == "__main__":
    migrate()
