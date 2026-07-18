import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

def reset_gemini_quota(user_id=1):
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("DATABASE_URL not found")
        return

    try:
        conn = psycopg.connect(db_url)
        cur = conn.cursor()
        
        cur.execute("UPDATE users SET gemini_quota_exceeded = False WHERE id = %s", (user_id,))
        conn.commit()
        
        print(f"Successfully reset gemini_quota_exceeded for user {user_id}")
            
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error resetting quota: {e}")

if __name__ == "__main__":
    reset_gemini_quota()
