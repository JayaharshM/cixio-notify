import os
import asyncpg
from fastapi import Request

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/notify_db")

class PostgresConnectionManager:
    def __init__(self):
        self.pool = None

    async def connect(self):
        self.pool = await asyncpg.create_pool(DATABASE_URL)
        print("PostgreSQL connection pool established.")

    async def init_db(self):
        if not self.pool:
            return
        async with self.pool.acquire() as conn:
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS notification_schedules (
                    id VARCHAR(50) PRIMARY KEY,
                    user_id VARCHAR(50),
                    channel VARCHAR(20),
                    recipient TEXT,
                    template VARCHAR(100),
                    payload JSONB,
                    scheduled_at TIMESTAMPTZ,
                    status VARCHAR(20),
                    created_at TIMESTAMPTZ,
                    updated_at TIMESTAMPTZ
                )
            ''')
            print("Database schemas initialized.")

    async def close(self):
        if self.pool:
            await self.pool.close()
            print("PostgreSQL connection pool closed.")

db_manager = PostgresConnectionManager()

async def get_db_connection(request: Request):
    async with request.app.state.db_pool.acquire() as connection:
        yield connection
