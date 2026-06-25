import os
from dotenv import load_dotenv

load_dotenv()

ENV = os.getenv("ENV", "dev")

HUBSPOT_API_BASE_URL = os.getenv("HUBSPOT_API_BASE_URL", "https://api.hubapi.com")
HUBSPOT_TIMEOUT_SECONDS = int(os.getenv("HUBSPOT_TIMEOUT_SECONDS", "30"))

HUBSPOT_REQUESTS_PER_WINDOW = int(os.getenv("HUBSPOT_REQUESTS_PER_WINDOW", "150"))
HUBSPOT_WINDOW_SECONDS = int(os.getenv("HUBSPOT_WINDOW_SECONDS", "10"))

DLT_PIPELINE_NAME = os.getenv("DLT_PIPELINE_NAME", "hubspot_deals")
DLT_SCHEMA_NAME = os.getenv("DLT_SCHEMA_NAME", "public")

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "hubspot_dlt")
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")

API_TOKEN = os.getenv("API_TOKEN", "test-token")

DATABASE_URL = (
    f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
)

