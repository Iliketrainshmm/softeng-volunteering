import asyncio
import os
from pathlib import Path

import asyncpg


def init_db() -> None:
    """helper method to initialise the database"""
    with open(Path(__file__).parent / "sql" / "schema.sql", "r") as f:
        schema_sql = f.read()

    async def _run() -> None:
        conn = await asyncpg.connect(os.environ["DATABASE_URL"])
        try:
            await conn.execute(schema_sql)
            print("Schema applied")
        finally:
            await conn.close()

    asyncio.run(_run())


if __name__ == "__main__":
    init_db()
