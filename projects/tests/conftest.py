import os
import pytest_asyncio
from backend.database.db import init_db, get_db_path

@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    db_file = get_db_path()
    if os.path.exists(db_file):
        try:
            os.remove(db_file)
        except PermissionError:
            pass
    await init_db()
