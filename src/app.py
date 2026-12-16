"""Точка входа приложения кулинарной книги."""

from fastapi import FastAPI

from src import models
from src.database import engine
from src.routes import router

app = FastAPI(
    title="Кулинарная книга",
    description=(
        "API кулинарной книги для фронтенда. Первый экран — таблица "
        "рецептов (название, количество просмотров, время приготовления), "
        "второй — карточка рецепта (название, время, ингредиенты, "
        "описание). Открытие карточки увеличивает счётчик просмотров "
        "рецепта."
    ),
    version="1.0.0",
)

app.include_router(router)


@app.on_event("startup")
async def create_tables() -> None:
    """Создаёт таблицы в базе при запуске приложения."""
    async with engine.begin() as connection:
        await connection.run_sync(models.Base.metadata.create_all)


@app.on_event("shutdown")
async def dispose_engine() -> None:
    """Закрывает соединения с базой при остановке приложения."""
    await engine.dispose()
