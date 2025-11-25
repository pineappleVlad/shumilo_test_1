# Мини-CRM распределения лидов

## Запуск

```bash
pip install -r requirements.txt
uvicorn testovoe_1.app:app --reload
```

БД: SQLite файл `testovoe_1/testovoe.db` создаётся автоматически.

## Модель данных

- Оператор: `name`, `active`, `load_limit`.
- Лид: `external_id` (строковый внешний идентификатор).
- Источник: `name`.
- Связка оператора и источника: `weight` (вес/доля трафика).
- Обращение: связь с лидом, источником, оператором (опционально), `is_closed`, `payload`.

Активная нагрузка оператора — количество его обращений с `is_closed = false`.

## Распределение

- Лид определяется по `external_id`. Если нет — создаётся.
- Для источника берутся операторы из его конфигурации.
- Фильтрация: оператор активен и его текущая нагрузка меньше `load_limit`.
- Выбор оператора: случайный с вероятностью `weight / сумма(weight)` среди подходящих.
- Если подходящих нет — обращение создаётся без оператора.

Чтобы освободить нагрузку, можно закрывать обращения: `PATCH /contacts/{id}/close`.

## Основные эндпоинты

- POST `/operators`
- GET `/operators`
- PATCH `/operators/{id}`
- POST `/sources`
- GET `/sources`
- PUT `/sources/{id}/weights`
- GET `/sources/{id}/weights`
- POST `/contacts`
- PATCH `/contacts/{id}/close`
- GET `/leads`
- GET `/reports/distribution`


