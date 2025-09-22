# Тестирование

1. Запустить docker compose (см. [README.md](README.md)).
2. Запустить задачу скрапинга:
```bash
curl -X POST "http://localhost:8000/parse-quotes-task"
```
**Ожидаемый ответ** (202):
```json
{"task_id": "<celery-task-id>"}
```

3. Проверить статус выполнения можно в логах

4. Получить цитаты:
```bash
curl "http://localhost:8000/quotes?limit=5"
```
**Ожидаемый ответ** (200):
```json
[
  {"author":"Albert Einstein","quote":"...","tags":["life","inspirational"],"added_at":"2023-XX-XXT...Z"},
  ...
]
```

5. Фильтрация по автору:
```bash
curl "http://localhost:8000/quotes?author=Einstein&limit=10"
```

6. Фильтрация по тегу:
```bash
curl "http://localhost:8000/quotes?tag=life&limit=10"
```

7. Фильтрация по автору и по тегу:
```bash
curl "http://localhost:8000/quotes?author=Einstein&tag=life&limit=10"
```

Если база пуста — возвращается пустой массив `[]`.

