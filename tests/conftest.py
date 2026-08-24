import pytest_asyncio
from forge.db.session import init_db

@pytest_asyncio.fixture(autouse=True)
async def setup_test_db():
    await init_db()
