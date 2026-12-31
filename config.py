import os
from dotenv import load_dotenv

# Load variables from the .env file in the root directory
load_dotenv()

# Securely fetch the Gemini API Key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("CRITICAL ERROR: GEMINI_API_KEY is not set in the .env file. Please add it before running the system.")

# You can also set up your database paths here if needed globally
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SQL_DB_PATH = os.path.join(BASE_DIR, "Databases", "operational.db")
ANALYTICS_DB_PATH = os.path.join(BASE_DIR, "Databases", "analytics.duckdb")
POLICY_DB_PATH = os.path.join(BASE_DIR, "Databases", "policy_vector_db.json")