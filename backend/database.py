
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase

load_dotenv()

database_url = os.getenv("DATABASE_URL")

if database_url:
    # Normalize PostgreSQL connection URL for psycopg.
    if database_url.startswith("postgres://"):
        database_url = database_url.replace(
            "postgres://", "postgresql+psycopg://", 1
        )
    elif database_url.startswith("postgresql://"):
        database_url = database_url.replace(
            "postgresql://", "postgresql+psycopg://", 1
        )

    # Require SSL for cloud database connections such as Neon.
    database_url = make_url(database_url).update_query_dict(
        {"sslmode": "require"}
    )

else:
    # Local development database (Docker).
    database_url = (
        f"postgresql+psycopg://"
        f"{os.getenv('POSTGRES_USER')}:"
        f"{os.getenv('POSTGRES_PASSWORD')}@"
        f"{os.getenv('POSTGRES_HOST', 'localhost')}:"
        f"{os.getenv('POSTGRES_PORT', '5432')}/"
        f"{os.getenv('POSTGRES_DB')}"
    )

engine = create_engine(
    database_url,
    echo=False,
    pool_pre_ping=True,
    pool_recycle=300,
)


class Base(DeclarativeBase):
    pass
