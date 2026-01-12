import os
from dotenv import load_dotenv
from psycopg_pool import ConnectionPool

load_dotenv()

class DbSingleton:
    _pool = None

    @classmethod
    def get_pool(cls):
        if cls._pool is None:
            dsn = os.getenv("DATABASE_URL")
            if not dsn:
                raise RuntimeError("Falta DATABASE_URL en .env")

            cls._pool = ConnectionPool(
                conninfo=dsn,
                min_size=1,
                max_size=10,
                timeout=30
            )
        return cls._pool
