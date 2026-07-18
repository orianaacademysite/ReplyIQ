import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

def check_db():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("DATABASE_URL not found")
        return

    try:
        conn = psycopg.connect(db_url)
        cur = conn.cursor()
        
        print("--- Table: users ---")
        cur.execute("SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'users'")
        for col in cur.fetchall():
            print(f"Column: {col[0]}, Type: {col[1]}")
            
        print("\n--- Users Count ---")
        cur.execute("SELECT COUNT(*) FROM users")
        print(f"Total Users: {cur.fetchone()[0]}")
        
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error checking DB: {e}")

if __name__ == "__main__":
    check_db()
