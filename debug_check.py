"""Temporary helper: finds out why login fails. Run:  python debug_check.py"""
import getpass
import tomllib

import bcrypt
from supabase import create_client

with open(".streamlit/secrets.toml", "rb") as f:
    secrets = tomllib.load(f)

print("Keys found in secrets.toml:", list(secrets.keys()))

key = secrets.get("SUPABASE_KEY") or secrets.get("SUPABASE_SECRET_KEY")
client = create_client(secrets["SUPABASE_URL"], key)
rows = client.table("teachers").select("*").execute().data

print(f"\nRows in 'teachers' table: {len(rows)}")
for r in rows:
    pw_col = "password_hash" if "password_hash" in r else "password"
    stored = r.get(pw_col) or ""
    print(f"  username={r['username']!r}  name={r.get('name')!r}  "
          f"password column={pw_col!r}  hash starts with={stored[:7]!r}")

if not rows:
    print("\n>> The table is empty. Registration never saved a row.")
    raise SystemExit

username = input("\nUsername you type on the login page: ")
password = getpass.getpass("Password you type on the login page (hidden): ")

match = [r for r in rows if r["username"] == username.strip()]
if not match:
    print("\n>> No row has exactly this username. Compare it with the list above "
          "(capital letters, @, spaces).")
    raise SystemExit

r = match[0]
stored = r.get("password_hash") or r.get("password") or ""
try:
    ok = bcrypt.checkpw(password.encode(), stored.encode())
except ValueError:
    print("\n>> The stored password is not a bcrypt hash (should start with $2b$).")
    raise SystemExit

print("\n>> Password matches. Login should work." if ok
      else "\n>> Username found, but the password is different from the one used at registration.")

# ---- also test the app's own login function (uses your local src/database/db.py) ----
print("\n--- Testing the app's own code path ---")
import warnings
warnings.filterwarnings("ignore")
import logging
logging.disable(logging.CRITICAL)

try:
    from src.database import db
    print("db.py used by the app:", db.__file__)
    result = db.teacher_login(username.strip(), password)
    print(">> App login function result:",
          "SUCCESS (teacher found)" if result else "FAILED (returned None)")
except Exception as e:
    print(">> App login function crashed:", repr(e))