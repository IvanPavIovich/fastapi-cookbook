"""Подключение к базе данных кулинарной книги."""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base

DATABASE_URL = "sqlite+aiosqlite:///./recipes.db"

engine = create_async_engine(DATABASE_URL, echo=False)

Base = declarative_base()


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Возвращает асинхронную сессию базы данных для обработки запроса."""
    async with AsyncSession(engine, expire_on_commit=False) as session:
        yield session
