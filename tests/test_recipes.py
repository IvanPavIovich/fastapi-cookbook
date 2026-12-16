"""Тесты эндпоинтов API кулинарной книги."""

from typing import Any, Dict

import pytest
from fastapi.testclient import TestClient


def test_get_recipes_empty(client: TestClient) -> None:
    """Пустая база возвращает пустой список рецептов."""
    response = client.get("/recipes")
    assert response.status_code == 200
    assert response.json() == []


def test_create_recipe(
    client: TestClient,
    sample_recipe_payload: Dict[str, Any],
) -> None:
    """POST /recipes создаёт рецепт с нулевым числом просмотров."""
    response = client.post("/recipes", json=sample_recipe_payload)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Блины"
    assert data["cooking_time_minutes"] == 30
    assert data["views"] == 0


def test_get_recipe_detail_and_views_increment(
    client: TestClient,
    sample_recipe_payload: Dict[str, Any],
) -> None:
    """GET /recipes/{id} возвращает детали и увеличивает счётчик просмотров."""
    created = client.post("/recipes", json=sample_recipe_payload).json()
    recipe_id = created["id"]

    first_detail = client.get(f"/recipes/{recipe_id}")
    assert first_detail.status_code == 200
    detail_data = first_detail.json()
    assert detail_data["id"] == recipe_id
    assert detail_data["title"] == "Блины"
    assert detail_data["cooking_time_minutes"] == 30
    assert detail_data["description"] == sample_recipe_payload["description"]
    assert detail_data["ingredients"] == [
        {"title": "Мука пшеничная"},
        {"title": "Молоко"},
        {"title": "Яйца"},
    ]

    second_detail = client.get(f"/recipes/{recipe_id}")
    assert second_detail.status_code == 200

    recipes = client.get("/recipes").json()
    assert len(recipes) == 1
    assert recipes[0]["views"] == 2


def test_get_recipes_sorting(client: TestClient) -> None:
    """Список сортируется по просмотрам (убыв.), затем по времени (возр.)."""
    slow_recipe = client.post(
        "/recipes",
        json={
            "title": "Борщ",
            "cooking_time_minutes": 90,
            "description": "Варить бульон и овощи.",
            "ingredients": [{"title": "Свёкла"}],
        },
    ).json()
    fast_recipe = client.post(
        "/recipes",
        json={
            "title": "Омлет",
            "cooking_time_minutes": 10,
            "description": "Взбить яйца и пожарить.",
            "ingredients": [{"title": "Яйца"}],
        },
    ).json()
    popular_recipe = client.post(
        "/recipes",
        json={
            "title": "Сырники",
            "cooking_time_minutes": 25,
            "description": "Смешать творог с мукой и обжарить.",
            "ingredients": [{"title": "Творог"}],
        },
    ).json()

    client.get(f"/recipes/{popular_recipe['id']}")
    client.get(f"/recipes/{popular_recipe['id']}")
    client.get(f"/recipes/{slow_recipe['id']}")
    client.get(f"/recipes/{fast_recipe['id']}")

    response = client.get("/recipes")
    assert response.status_code == 200
    titles = [item["title"] for item in response.json()]
    assert titles == ["Сырники", "Омлет", "Борщ"]


def test_get_recipe_not_found(client: TestClient) -> None:
    """Запрос несуществующего рецепта возвращает 404."""
    response = client.get("/recipes/9999")
    assert response.status_code == 404


def test_get_recipe_invalid_id(client: TestClient) -> None:
    """Идентификатор меньше 1 отклоняется валидацией."""
    response = client.get("/recipes/0")
    assert response.status_code == 422


@pytest.mark.parametrize(
    "invalid_payload",
    [
        {
            "title": "",
            "cooking_time_minutes": 15,
            "description": "Описание",
            "ingredients": [{"title": "Вода"}],
        },
        {
            "title": "Суп",
            "cooking_time_minutes": 0,
            "description": "Описание",
            "ingredients": [{"title": "Вода"}],
        },
        {
            "title": "Суп",
            "cooking_time_minutes": 15,
            "description": "Описание",
            "ingredients": [],
        },
    ],
)
def test_create_recipe_validation_errors(
    client: TestClient,
    invalid_payload: Dict[str, Any],
) -> None:
    """Некорректные данные нового рецепта возвращают 422."""
    response = client.post("/recipes", json=invalid_payload)
    assert response.status_code == 422
