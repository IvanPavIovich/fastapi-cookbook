# API кулинарной книги

Асинхронный сервис на FastAPI и SQLAlchemy для приложения кулинарной книги
с настроенным CI (GitHub Actions: pytest, black, isort, flake8, mypy).

## Запуск

```sh
pip install -r requirements.txt
uvicorn src.app:app --reload
```

Приложение поднимется на `http://127.0.0.1:8000`. Документация OpenAPI —
`http://127.0.0.1:8000/docs` и `http://127.0.0.1:8000/redoc`.

## Проверки и тесты

```sh
pip install -r requirements.txt -r requirements-dev.txt
pytest -v
black --check --diff src tests
isort --profile black --check-only --diff src tests
flake8 src tests
mypy src tests
```

## Устройство

| Путь | Что внутри |
|---|---|
| `src/app.py` | создание приложения, маршруты, инициализация таблиц |
| `src/database.py` | подключение к SQLite через `aiosqlite`, зависимость сессии |
| `src/models.py` | модели SQLAlchemy: `Recipe`, `Ingredient` |
| `src/schemas.py` | схемы Pydantic для входа и ответов API |
| `src/routes.py` | эндпоинты `/recipes` |
| `tests/` | тесты эндпоинтов на `pytest` и `TestClient` |
| `.github/workflows/ci.yml` | CI-проверки на каждый `push` и `pull_request` |

## Эндпоинты

- `GET /recipes` — таблица рецептов: идентификатор, название, количество
  просмотров, время приготовления. Сортировка по просмотрам (по убыванию),
  при равенстве — по времени приготовления (по возрастанию).
- `GET /recipes/{recipe_id}` — карточка рецепта: название, время,
  ингредиенты, описание. Каждое открытие увеличивает счётчик просмотров.
- `POST /recipes` — создаёт рецепт с ингредиентами, возвращает строку таблицы.
