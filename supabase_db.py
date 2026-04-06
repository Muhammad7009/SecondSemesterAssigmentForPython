from supabase import create_client
from dotenv import load_dotenv
import os

# 1️⃣ Load .env
load_dotenv(dotenv_path=".env")


# 2️⃣ Get variables
SUPABASE_URL =  os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# 3️⃣ Check if they loaded
if not SUPABASE_URL or not SUPABASE_KEY:
    print(SUPABASE_KEY,SUPABASE_URL)
    raise Exception("Supabase URL or KEY not found. Check your .env file!")

# 4️⃣ Create client
def get_supabase():
    return create_client(SUPABASE_URL, SUPABASE_KEY)

