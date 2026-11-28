# Кадровый сервис

FastAPI обслуживает вход, профиль сотрудника и внутренний кадровый справочник. Страница написана на HTML, CSS и JavaScript. Сервис использует отдельную базу PostgreSQL `employee_db`.

## Структура

```text
app/api/           HTTP-маршруты
app/services/      Логика входа и кадрового справочника
app/repositories/  Запросы к БД
app/models/        Модели SQLAlchemy
app/schemas/       Схемы запросов и ответов
app/core/          Настройки, подключение к БД и работа с токенами
app/static/        HTML, CSS и JavaScript
migrations/        Миграции Alembic
```

В этой слоистой архитектуре маршруты вызывают сервисы, сервисы читают и сохраняют данные через репозитории. SQLAlchemy работает с PostgreSQL через `asyncpg`, PyJWT обрабатывает токены, а `pwdlib` с Argon2 — пароли. Версии пакетов зафиксированы в `requirements.txt`.

## Запуск

Для первого запуска подготовьте PostgreSQL и окружение Python 3.13. Начните из корня репозитория.

```sh
python3 employee-service/postgres/configure_local.py
docker compose up -d --wait postgres
cd employee-service
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

В каталоге `employee-service/` загрузите настройки, примените миграции и задайте пароли демопользователям при первом заполнении.

```sh
set -a
. ./.env
set +a
.venv/bin/alembic upgrade head
.venv/bin/python -m app.seed_demo
.venv/bin/uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
```

Для повторного запуска поднимите PostgreSQL, загрузите `.env` в текущую оболочку и выполните команду Uvicorn. [Вход и профиль](http://localhost:8000)
