# Вариант 2. Сервис бронирования переговорных

## Структура проекта

```text
L-W-Python/
├── app.py
├── booking_service.py
├── requirements.txt
├── requirements-dev.txt
├── README.md
├── pyproject.toml
├── examples/
│   └── config.json
├── tests/
│   ├── test_api.py
│   ├── test_booking_service.py
│   ├── __init__.py
│   └── conftest.py
├── .github/
│   ├── workflows/
│   │   └── ci.yml
```
- app.py — HTTP API.
- booking_service.py — бизнес-логика.
- examples/config.json — начальные данные.
- tests/ — автоматические тесты.
- requirements.txt — основные зависимости.
- requirements-dev.txt — зависимости разработки.
- .github/workflows/ci.yml — GitHub Actions.

## Требования

- Python 3.12.
- pip.

## Установка

1. Установите Python 3.12.
2. Откройте терминал в корне проекта.
3. Cоздайте виртуальное окружение:

   **Windows**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

   **macOS / Linux**
   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   ```

4. Установите зависимости:

   ```bash
   pip install -r requirements.txt
   ```

5. Запустите сервер из корня проекта:

   ```bash
   python -m uvicorn app:app
   ```
   
По умолчанию используется `examples/config.json`.

Для указания другого файла конфигурации используйте APP_CONFIG.

Windows PowerShell:
```powershell
$env:APP_CONFIG="config.json"
python -m uvicorn app:app
```
macOS / Linux:
```bash
APP_CONFIG="config.json" python -m uvicorn app:app
```
Документация API: http://127.0.0.1:8000/docs

## HTTP-запросы

Начальное состояние:

    GET /state

Или
```bash
curl http://127.0.0.1:8000/state
```
Ответ 200.

    {"active_ids":[]}

Создание бронирования:

    POST /bookings

Тело:

    {"id":"b1","room":"A","start":10,"end":12}
Или
```bash
curl -X POST http://127.0.0.1:8000/bookings \
  -H "Content-Type: application/json" \
  -d '{"id":"b1","room":"A","start":10,"end":12}'
```
Ответ 201.

    {"id":"b1"}

Получение состояния:

    GET /state
Или
```bash
curl http://127.0.0.1:8000/state
```
Ответ 200.

    {"active_ids":["b1"]}

Попытка пересекающегося бронирования:

    POST /bookings

Тело:

    {"id":"b2","room":"A","start":11,"end":12}
Или
```bash
curl -X POST http://127.0.0.1:8000/bookings \
  -H "Content-Type: application/json" \
  -d '{"id":"b2","room":"A","start":11,"end":12}'
```
Ответ 409.

    {"detail":"overlap"}

Отмена бронирования:

    DELETE /bookings/b1
Или
```bash
curl -X DELETE http://127.0.0.1:8000/bookings/b1
```
Ответ 204.

После отмены:

    GET /state
Или
```bash
curl http://127.0.0.1:8000/state
```
Ответ 200:

    {"active_ids":[]}

## Бизнес-правила

Проверки выполняются в следующем порядке:

1. Повторное использование ID — 409 duplicate_id.
2. Неизвестная комната — 404 unknown_room.
3. Некорректный интервал — 422 invalid_interval.
4. Пересечение бронирований — 409 overlap.

Отмена неактивной брони: 404 not_active.

Интервалы имеют вид [start, end). Поэтому интервалы [10, 12) и [12, 13) не пересекаются.

ID отклонённой операции остаётся доступным.

ID успешно созданной брони остаётся занятым после отмены до завершения процесса сервера.

## Тестирование
1. Cоздайте виртуальное окружение:

   **Windows**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

   **macOS / Linux**
   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   ```

2. Установите зависимости:
   ```bash
   pip install -r requirements-dev.txt
   ```
3. Запуск всех тестов:
   ```bash
   python -m pytest -q
   ```
4. Проверка линтером:
   ```bash
   ruff check .
   ```
Тесты включают:

- HTTP-тесты успешных операций.
- Проверку всех бизнес-ошибок.
- Проверку стандартных ответов FastAPI 422.
- Проверку неизменности состояния после отказов.
- Контрольный сценарий варианта.
- Unit-тесты BookingService.

## GitHub Actions

Workflow автоматически запускается при push
и pull_request.

Он устанавливает Python 3.12,
зависимости из requirements-dev.txt,
запускает pytest и Ruff.

Любая ошибка тестов или линтера
делает проверку неуспешной.

## Ссылки на проверки Pull Request

После публикации проекта на GitHub необходимо
добавить реальные ссылки:

1. Первый запуск CI с ошибкой:
   [https://github.com/SonyaKamaldinova/L-W-Python/actions/runs/51364696327]

2. Повторный запуск CI после исправления:
   []
