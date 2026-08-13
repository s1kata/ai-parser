# ai-parser — разбор договоров через AI

Pet-проект: загружаешь договор (PDF/DOCX) → парсится текст → **GigaChat** достаёт стороны, сумму, дату и риски. Есть FastAPI-эндпоинт и Telegram-бот.

## Архитектура

```text
Telegram-бот  →  POST /parse  →  parse.py (текст)  →  GigaChat (JSON-анализ)
     bot.py           server.py
```

## Стек

- Python
- FastAPI + Uvicorn
- python-telegram-bot
- pypdf / python-docx (через `parse.py`)
- GigaChat SDK

## Быстрый старт

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# заполните BOT_TOKEN и GIGACHAT_CREDENTIALS
```

Запуск API:

```bash
uvicorn server:app --reload --port 8000
```

Запуск бота:

```bash
python bot.py
```

Проверка:

```bash
curl http://localhost:8000/health
```

## Переменные окружения

| Переменная | Назначение |
|------------|------------|
| `BOT_TOKEN` | Токен Telegram-бота |
| `PARSE_URL` | URL парсера для бота (по умолчанию `http://localhost:8000/parse`) |
| `GIGACHAT_CREDENTIALS` | Учётные данные GigaChat |
| `GIGACHAT_VERIFY_SSL` | `true`/`false` проверка SSL |

`.env` в репозиторий не коммитить.

## Структура

```text
server.py           # FastAPI /parse
bot.py              # Telegram-бот
parse.py            # извлечение текста из файлов
index.html          # простая веб-обвязка
requirements.txt
```

## Статус

Экспериментальный R&D-проект. Для продакшен-кейсов смотрите TravelHub и [`automatize`](https://github.com/s1kata/automatize).

## Автор

Ильяс ([s1kata](https://github.com/s1kata))