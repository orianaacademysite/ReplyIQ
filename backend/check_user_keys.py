import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

def check_user_keys():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("DATABASE_URL not found")
        return

    try:
        conn = psycopg.connect(db_url)
        cur = conn.cursor()
        
        cur.execute("SELECT id, name, email, gemini_api_key_enc, huggingface_api_key_enc, gemini_quota_exceeded FROM users")
        rows = cur.fetchall()
        
        print(f"{'ID':<5} {'Name':<15} {'Email':<25} {'Gemini':<10} {'HF':<10} {'Quota Excl':<10}")
        print("-" * 80)
        
        for row in rows:
            uid, name, email, g_key, hf_key, quota = row
            has_g = "Yes" if g_key else "No"
            has_hf = "Yes" if hf_key else "No"
            print(f"{uid:<5} {name:<15} {email:<25} {has_g:<10} {has_hf:<10} {quota}")
            
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error checking user keys: {e}")

if __name__ == "__main__":
    check_user_keys()
