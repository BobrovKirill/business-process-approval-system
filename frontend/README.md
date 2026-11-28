# Интерфейс согласований

Приложение на Angular 22, TypeScript и SCSS. Используем **Feature-based Architecture**. Страницы, маршруты и клиент API каждой функции лежат рядом. Общая оболочка содержит навигацию и область для активной страницы.

## Структура

```text
src/app/app.routes.ts  Маршруты приложения
src/app/layout/        Общая оболочка
src/app/tickets/       Страницы тикетов, маршруты и клиент API
src/app/health/        Экран проверки связи с API
src/styles/            Общие стили, переменные и подключение шрифтов
public/                Статические файлы
```

Маршрутизацию обеспечивает `@angular/router`. Для HTTP-запросов используются `HttpClient` из `@angular/common/http`, RxJS и типы из `@project/contracts`.

## Запуск

После `npm ci` выполните из корня репозитория `npm run dev:frontend`. Для работы с данными запустите NestJS во втором терминале командой `npm run dev:backend`. Адрес API для локального прокси задан в `frontend/proxy.conf.json`. [Открыть интерфейс](http://localhost:4200)
