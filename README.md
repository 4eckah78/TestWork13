# Quotes Scraper Service (FastAPI + Celery + MongoDB + Redis)

**Описание:** сервис для скрапинга цитат с сайта `http://quotes.toscrape.com`, сохранения в MongoDB и выдачи через API на FastAPI. Celery использует Redis как брокер.

## Структура проекта
```
quotes_scraper_service/
├─ app/
│  ├─ main.py             # FastAPI приложение (эндпоинты)
│  ├─ celery_worker.py    # Celery worker and app factory
│  ├─ scraper.py          # Логика скрапинга
│  ├─ models.py           # Pydantic модели и Mongo helper
│  ├─ settings.py         # Конфигурации (env)
│  └─ requirements.txt    # зависимости
├─ Dockerfile
├─ docker-compose.yml
└─ README.md
```

## Быстрый запуск (Docker, рекомендуется)
1. Убедитесь, что установлены Docker и docker-compose (или Docker Desktop).
2. В корне проекта запустите:
```bash
docker compose up --build
```

3. После старта сервисов FastAPI будет доступен по `http://localhost:8000`.

## Эндпоинты
- `POST /parse-quotes-task` — запускает задачу скрапинга (возвращает `task_id`).
- `GET  /quotes` — возвращает цитаты из MongoDB. Поддерживает фильтрацию по `author` и `tag`


## Тестирование

см. файл [TESTING.md](TESTING.md)

