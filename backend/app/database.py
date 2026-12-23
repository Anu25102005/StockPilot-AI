
import os
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SECRET_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Supabase credentials are missing")

# Privileged backend database client.
# Keep this client separate from user authentication sessions.
supabase: Client = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)

# Separate authentication client.
# Login sessions must not modify the database client's session.
supabase_auth: Client = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)

print("Supabase database and authentication clients initialized!")
