# API согласований

Сервис на NestJS 12 и TypeScript. Архитектура — **Modular Monolith + Feature-based + Layered Architecture**. Предметные модули работают в одном приложении. Внутри модуля контроллер принимает HTTP-запрос, сервис выполняет бизнес-правила, а репозиторий TypeORM обращается к PostgreSQL.

## Структура

```text
src/main.ts            Точка входа
src/modules/tickets/   Контроллер, сервис и сущности тикетов
src/config/            Настройки подключения к БД
src/database/          DataSource, миграции и демоданные
scripts/               Подготовка локальной базы
```

Пакет `@nestjs/typeorm` связывает NestJS с TypeORM, `pg` служит драйвером PostgreSQL. Типы HTTP берём из `@project/contracts`.

## Запуск

Для первого запуска нужны Docker Compose, Python 3 и установленные через `npm ci` зависимости. Из корня репозитория подготовьте базу `approval_db` и примените миграции.

```sh
python3 employee-service/postgres/configure_local.py
docker compose up -d --wait postgres
npm run db:setup -w backend
npm run build:contracts
npm run build -w backend
npm run migration:run -w backend
```

Чтобы заполнить пустую базу тремя примерами тикетов, выполните `npm run seed:tickets -w backend`. При работающем PostgreSQL для запуска API достаточно команды `npm run dev:backend` из корня. [Проверка связи](http://localhost:3000/api/health)
