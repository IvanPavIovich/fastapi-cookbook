"""Схемы Pydantic: входные данные и ответы API."""

from typing import List

from pydantic import BaseModel, Field


class IngredientIn(BaseModel):
    """Ингредиент во входных данных рецепта."""

    title: str = Field(
        ...,
        title="Название ингредиента",
        description="Например: «Мука пшеничная».",
        min_length=1,
        max_length=100,
        example="Мука пшеничная",
    )


class RecipeIn(BaseModel):
    """Данные нового рецепта для создания."""

    title: str = Field(
        ...,
        title="Название блюда",
        description="Короткое название, которое видно в таблице рецептов.",
        min_length=1,
        max_length=255,
        example="Блины",
    )
    cooking_time_minutes: int = Field(
        ...,
        title="Время приготовления, минуты",
        description="Целое положительное число минут.",
        ge=1,
        example=30,
    )
    description: str = Field(
        ...,
        title="Текстовое описание",
        description="Пошаговое описание приготовления блюда.",
        min_length=1,
        example="Смешайте муку, молоко и яйца. Обжарьте блины на сковороде.",
    )
    ingredients: List[IngredientIn] = Field(
        ...,
        title="Список ингредиентов",
        description="Минимум один ингредиент.",
        min_items=1,
    )


class IngredientOut(BaseModel):
    """Ингредиент в ответе API."""

    title: str = Field(..., title="Название ингредиента")

    class Config:
        orm_mode = True


class RecipeListItem(BaseModel):
    """Строка таблицы рецептов для первого экрана."""

    id: int = Field(..., title="Идентификатор рецепта")
    title: str = Field(..., title="Название блюда")
    views: int = Field(..., title="Количество просмотров")
    cooking_time_minutes: int = Field(
        ...,
        title="Время приготовления, минуты",
    )

    class Config:
        orm_mode = True


class RecipeDetail(BaseModel):
    """Детальная информация о рецепте для второго экрана."""

    id: int = Field(..., title="Идентификатор рецепта")
    title: str = Field(..., title="Название блюда")
    cooking_time_minutes: int = Field(
        ...,
        title="Время приготовления, минуты",
    )
    ingredients: List[IngredientOut] = Field(
        ...,
        title="Список ингредиентов",
    )
    description: str = Field(..., title="Текстовое описание")

    class Config:
        orm_mode = True
