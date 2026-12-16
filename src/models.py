"""Модели SQLAlchemy: рецепты и их ингредиенты."""

from sqlalchemy import Column, ForeignKey, Integer, String, Text

from src.database import Base


class Recipe(Base):
    """Рецепт блюда."""

    __tablename__ = "recipes"

    id: int = Column(Integer, primary_key=True, index=True)
    title: str = Column(String, index=True, nullable=False)
    cooking_time_minutes: int = Column(Integer, nullable=False)
    description: str = Column(Text, nullable=False)
    views: int = Column(Integer, default=0, nullable=False)


class Ingredient(Base):
    """Ингредиент рецепта."""

    __tablename__ = "ingredients"

    id: int = Column(Integer, primary_key=True, index=True)
    recipe_id: int = Column(
        Integer,
        ForeignKey("recipes.id"),
        nullable=False,
        index=True,
    )
    title: str = Column(String, nullable=False)
