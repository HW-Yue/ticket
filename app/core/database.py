import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
engine = create_engine(
    URL.create(
        "mysql+pymysql",
        username=os.getenv("DB_USER", "ticket_app"),
        password=os.environ["DB_PASSWORD"],
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "ticket_demo"),
        query={"charset": "utf8mb4"},
    ),
    pool_pre_ping=True,
    pool_size=3,
    max_overflow=7,
)
