# Тема курсовой работы

Курсовая работа «Разработка системы автоматизированного управления бизнес-процессами с настраиваемыми маршрутами согласования».

### Куратор
    Бобрышева Анна 

### Автор:
    Бобров Кирилл

## Структура

```text
frontend/          Angular 22, TypeScript, SCSS
backend/           NestJS 12, TypeScript, API согласований
contracts/         @project/contracts — общие типы запросов и ответов
employee-service/  FastAPI, кадровый справочник и вход сотрудников
```

Три пакета TypeScript объединены в npm workspaces с одним корневым `package-lock.json`. Кадровый сервис использует своё окружение Python.

## Запуск

В проекте используются Node.js 24.15.0 и npm 11.12.1. При первом запуске из корня репозитория установите зависимости и подготовьте PostgreSQL по [инструкции бэкенда](backend/README.md#запуск).

```sh
nvm install
nvm use
npm ci
```

Откройте два терминала в корне проекта и выполните `nvm use` в каждом. В первом запустите `npm run dev:backend`, во втором — `npm run dev:frontend`. Angular перенаправляет запросы `/api/**` на NestJS. [Интерфейс](http://localhost:4200) · [Проверка API](http://localhost:3000/api/health)

Кадровый сервис запускается отдельно. [Инструкция FastAPI](employee-service/README.md#запуск)

## Команды из корня

| Команда | Назначение |
| --- | --- |
| `npm run dev:frontend` | Запустить Angular |
| `npm run dev:backend` | Запустить NestJS |
| `npm run build:contracts` | Пересобрать общие типы |
| `npm run build` | Собрать контракты, бэкенд и фронтенд |
| `npm run lint` / `npm run lint:fix` | Проверить стиль обоих приложений или применить исправления |
| `npm test -w frontend` / `npm test -w backend` | Запустить тесты выбранного приложения |
| `npm run test:e2e -w backend` | Запустить HTTP-тесты NestJS |

## Общие контракты

Angular и NestJS импортируют типы HTTP из локального пакета `@project/contracts`. Например, `MainTicketListItem` описывает элемент списка главных тикетов.

## Сборка

Результаты сборки находятся в `frontend/dist/frontend/browser/`, `backend/dist/` и `contracts/dist/`. Команда `npm run start:prod -w backend` запускает собранный API.
