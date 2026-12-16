"""Фикстуры pytest для тестирования API кулинарной книги."""

from pathlib import Path
from typing import Any, AsyncGenerator, Dict, Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from src import app as app_module
from src import database
from src.database import get_session


@pytest.fixture()
def client(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Generator[TestClient, None, None]:
    """Возвращает TestClient с изолированной временной базой SQLite."""
    database_file = tmp_path / "test_recipes.db"
    test_engine = create_async_engine(
        f"sqlite+aiosqlite:///{database_file}",
        echo=False,
    )

    async def override_get_session() -> AsyncGenerator[AsyncSession, None]:
        async with AsyncSession(
            test_engine,
            expire_on_commit=False,
        ) as session:
            yield session

    monkeypatch.setattr(database, "engine", test_engine)
    app_module.app.dependency_overrides[get_session] = override_get_session

    try:
        with TestClient(app_module.app) as test_client:
            yield test_client
    finally:
        app_module.app.dependency_overrides.clear()


@pytest.fixture()
def sample_recipe_payload() -> Dict[str, Any]:
    """Возвращает валидные входные данные для создания рецепта."""
    return {
        "title": "Блины",
        "cooking_time_minutes": 30,
        "description": "Смешайте ингредиенты и обжарьте на сковороде.",
        "ingredients": [
            {"title": "Мука пшеничная"},
            {"title": "Молоко"},
            {"title": "Яйца"},
        ],
    }
