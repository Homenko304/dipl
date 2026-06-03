# Tactical Training Reference — Backend

REST API для електронного довідника тактичної підготовки з інтерактивними схемами.

## Стек

| Технологія | Версія | Призначення |
|---|---|---|
| Python | 3.12 | мова |
| FastAPI | ≥0.111 | веб-фреймворк |
| SQLAlchemy (async) | ≥2.0 | ORM |
| Alembic | ≥1.13 | міграції |
| asyncpg | ≥0.29 | async PostgreSQL драйвер |
| Pydantic v2 | ≥2.7 | валідація та серіалізація |
| python-jose | 3.3 | JWT токени |
| bcrypt | ≥4.0 | хешування паролів |
| PostgreSQL | 14+ | база даних |

## Структура проекту

```
├── app/
│   ├── features/
│   │   ├── auth/         # реєстрація, логін, /me
│   │   ├── topics/       # теми тактичної підготовки
│   │   ├── schemes/      # інтерактивні схеми (JSONB)
│   │   ├── terms/        # довідник термінів + пошук
│   │   └── files/        # завантаження файлів
│   ├── shared/
│   │   ├── config.py     # налаштування через .env
│   │   ├── database.py   # async engine + session
│   │   ├── models.py     # SQLAlchemy моделі
│   │   └── deps.py       # get_db, get_current_user, require_admin
│   └── main.py           # FastAPI app + CORS + StaticFiles
├── migrations/
│   └── versions/
│       └── a1b2c3d4e5f6_initial.py
├── uploads/              # завантажені файли (gitignored)
├── seed.py               # тестові дані (4 теми, схеми, терміни, адмін)
├── docker-compose.yml
├── Dockerfile
├── entrypoint.sh
├── requirements.txt
└── .env.example
```

## Швидкий старт — Docker

```bash
# Запустити БД + API (міграції та seed виконуються автоматично)
docker-compose up --build
```

| Сервіс | URL |
|---|---|
| API | http://localhost:8001 |
| Swagger UI | http://localhost:8001/docs |

| Роль | Email | Пароль |
|---|---|---|
| Адмін (головний) | `admin@homa.ua` | `admin123` |
| Викладач | `teacher@homa.ua` | `teacher123` |
| Курсант | `cadet@homa.ua` | `cadet123` |

Курсант реєструється через форму — роль `student` призначається автоматично. Роль змінює адмін через `/admin/users`.

## Швидкий старт — локально

```bash
# 1. Середовище
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Конфіг
cp .env.example .env
# відредагуй DATABASE_URL та SECRET_KEY

# 3. База даних
createdb homa
alembic upgrade head

# 4. Тестові дані
python seed.py

# 5. Запуск
uvicorn app.main:app --reload --port 8001
```

## Змінні середовища

| Змінна | Опис | Приклад |
|---|---|---|
| `DATABASE_URL` | async PostgreSQL URL | `postgresql+asyncpg://user:pass@localhost:5432/homa` |
| `SECRET_KEY` | 32+ символи для підпису JWT | `openssl rand -hex 32` |
| `ALGORITHM` | алгоритм JWT | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | TTL токена (хв) | `1440` (24год) |
| `UPLOADS_DIR` | директорія завантажень | `uploads` |

## API

### Auth

| Метод | URL | Auth | Опис |
|---|---|---|---|
| POST | `/auth/register` | — | реєстрація (роль: student) |
| POST | `/auth/login` | — | логін → JWT |
| GET | `/auth/me` | Bearer | поточний користувач |

### Topics

| Метод | URL | Auth | Опис |
|---|---|---|---|
| GET | `/topics` | — | список тем (`?category=`, `?skip=`, `?limit=`) |
| GET | `/topics/categories` | — | унікальні категорії |
| GET | `/topics/{id}` | — | деталь теми + schemes + terms_count + attachments |
| POST | `/topics` | admin | створити тему |
| PUT | `/topics/{id}` | admin | оновити тему |
| DELETE | `/topics/{id}` | admin | видалити тему (cascade) |

### Schemes

| Метод | URL | Auth | Опис |
|---|---|---|---|
| GET | `/topics/{id}/schemes` | — | список схем теми |
| GET | `/schemes/{id}` | — | схема з повним nodes_data |
| POST | `/topics/{id}/schemes` | admin | створити схему |
| PUT | `/schemes/{id}` | admin | оновити схему (full replace) |
| DELETE | `/schemes/{id}` | admin | видалити схему |

### Terms

| Метод | URL | Auth | Опис |
|---|---|---|---|
| GET | `/terms` | — | список / пошук (`?q=засідка`) |
| GET | `/terms/{id}` | — | термін |
| POST | `/terms` | admin | створити термін |
| PUT | `/terms/{id}` | admin | оновити термін |
| DELETE | `/terms/{id}` | admin | видалити термін |

### Files

| Метод | URL | Auth | Опис |
|---|---|---|---|
| GET | `/topics/{id}/attachments` | — | список вкладень теми |
| POST | `/topics/{id}/attachments` | admin | завантажити файл |
| POST | `/topics/{id}/cover` | admin | завантажити обкладинку |
| DELETE | `/attachments/{id}` | admin | видалити вкладення |

Статичні файли: `GET /uploads/topic_{id}/{filename}`

## Структура nodes_data

Поле `nodes_data` схеми зберігається в PostgreSQL JSONB:

```json
{
  "nodes": [
    {
      "id": "n1",
      "x": 100,
      "y": 200,
      "label": "1 взвод",
      "type": "unit",
      "description": "Перший взвод займає позицію на лівому фланзі",
      "color": null
    }
  ],
  "edges": [
    {
      "id": "e1",
      "source": "n1",
      "target": "n2",
      "label": "підтримує"
    }
  ]
}
```

Типи вузлів: `unit` | `position` | `action` | `area`

## Ролі

| Роль | Можливості |
|---|---|
| `student` | читання тем, схем, термінів, файлів |
| `admin` | повний CRUD + завантаження файлів |

Роль встановлюється вручну через БД або через `seed.py`. Реєстрація завжди дає `student`.

## Каскадні видалення

| Дія | Наслідок |
|---|---|
| Видалення Topic | видаляються Scheme та Attachment (CASCADE) |
| Видалення Topic | Term.topic_id → NULL (SET NULL) |
| Видалення User | Topic.created_by_id → NULL (SET NULL) |

## Міграції

```bash
alembic upgrade head                            # застосувати всі
alembic downgrade -1                            # відкотити одну
alembic revision --autogenerate -m "add X"     # нова міграція
```
