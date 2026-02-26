# src/core/create_tables.py
import asyncio
from src.core.database import Base, db_factory

async def reset_tables():
    engine = db_factory.engines["supabase"]  # <-- use supabase here
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Supabase tables created successfully")

if __name__ == "__main__":
    asyncio.run(reset_tables())