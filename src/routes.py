"""Маршруты API кулинарной книги."""

from typing import Any, Dict, List, Union

from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from src import models, schemas
from src.database import get_session

router = APIRouter(prefix="/recipes", tags=["Рецепты"])

NOT_FOUND_RESPONSES: Dict[Union[int, str], Dict[str, Any]] = {
    404: {"description": "Рецепт с таким идентификатором не найден"}
}


@router.get(
    "",
    response_model=List[schemas.RecipeListItem],
    summary="Список рецептов",
)
async def get_recipes(
    session: AsyncSession = Depends(get_session),
) -> List[models.Recipe]:
    """Возвращает рецепты для таблицы первого экрана.

    Поля строки: название, количество просмотров, время приготовления.
    Сортировка — по количеству просмотров по убыванию, при равенстве
    просмотров — по времени приготовления по возрастанию.
    """
    result = await session.execute(
        select(models.Recipe).order_by(
            models.Recipe.views.desc(),
            models.Recipe.cooking_time_minutes.asc(),
        )
    )
    return list(result.scalars().all())


@router.get(
    "/{recipe_id}",
    response_model=schemas.RecipeDetail,
    summary="Детальная информация о рецепте",
    responses=NOT_FOUND_RESPONSES,
)
async def get_recipe(
    recipe_id: int = Path(
        ...,
        title="Идентификатор рецепта",
        description="Число больше нуля.",
        ge=1,
    ),
    session: AsyncSession = Depends(get_session),
) -> schemas.RecipeDetail:
    """Возвращает карточку рецепта для второго экрана.

    Поля карточки: название, время приготовления, список ингредиентов,
    текстовое описание. Каждое открытие карточки увеличивает счётчик
    просмотров рецепта на единицу.
    """
    recipe = await session.get(models.Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(status_code=404, detail="Рецепт не найден")

    recipe.views += 1
    await session.commit()

    result = await session.execute(
        select(models.Ingredient)
        .where(models.Ingredient.recipe_id == recipe_id)
        .order_by(models.Ingredient.id)
    )
    ingredients = result.scalars().all()

    return schemas.RecipeDetail(
        id=recipe.id,
        title=recipe.title,
        cooking_time_minutes=recipe.cooking_time_minutes,
        ingredients=[
            schemas.IngredientOut.from_orm(ingredient)
            for ingredient in ingredients
        ],
        description=recipe.description,
    )


@router.post(
    "",
    response_model=schemas.RecipeListItem,
    status_code=201,
    summary="Создать рецепт",
)
async def create_recipe(
    recipe: schemas.RecipeIn,
    session: AsyncSession = Depends(get_session),
) -> models.Recipe:
    """Создаёт новый рецепт вместе с ингредиентами.

    Возвращает строку для таблицы рецептов: идентификатор, название,
    количество просмотров (у нового рецепта — ноль) и время приготовления.
    """
    new_recipe = models.Recipe(
        title=recipe.title,
        cooking_time_minutes=recipe.cooking_time_minutes,
        description=recipe.description,
    )
    session.add(new_recipe)
    await session.flush()
    for ingredient in recipe.ingredients:
        session.add(
            models.Ingredient(
                recipe_id=new_recipe.id,
                title=ingredient.title,
            )
        )
    await session.commit()
    await session.refresh(new_recipe)
    return new_recipe
