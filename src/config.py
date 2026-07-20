import os
from pathlib import Path
from dotenv import load_dotenv

# Path to root directory
ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env", override=True)

# MySQL Database Configuration
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", 3306))
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "retail_agent_assignment")
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")

# Tiger AI Gateway Configuration
TIGER_AI_GATEWAY_URL = os.getenv(
    "TIGER_AI_GATEWAY_URL",
    "https://api.ai-gateway.tigeranalytics.com/v1/chat/completions",
)
TIGER_AI_GATEWAY_API_KEY = os.getenv("TIGER_AI_GATEWAY_API_KEY", "")
TIGER_AI_GATEWAY_MODEL = os.getenv("TIGER_AI_GATEWAY_MODEL", "gpt-4o-mini")
