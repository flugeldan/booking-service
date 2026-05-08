# 🏨 Booking Service API

Production-ready REST API сервис бронирования переговорок и рабочих пространств. Построен с акцентом на корректность бизнес-логики, безопасность и архитектурные паттерны уровня Junior+/Middle.

## 🚀 Живая документация
> `https://your-domain.com/docs` ← Swagger UI с полной интерактивной документацией

---

## ⚙️ Технологический стек

| Слой | Технология |
|------|-----------|
| Framework | FastAPI |
| Database | PostgreSQL + SQLAlchemy 2.0 (async) |
| Migrations | Alembic |
| Validation | Pydantic v2 |
| Auth | JWT (PyJWT) — Access + Refresh токены |
| Password hashing | Passlib + bcrypt |
| Async driver | asyncpg |
| Task queue | Celery + Redis *(в разработке)* |
| Deploy | Docker Compose + Nginx + CI/CD *(в разработке)* |

---

## 🏗️ Архитектура

Проект построен по принципу **слоистой архитектуры** с чётким разделением ответственности:

```
app/
├── api/          # Роутеры — приём HTTP запросов, валидация входных данных
├── services/     # Бизнес-логика — правила домена, оркестрация операций
├── repositories/ # Слой данных — все операции с БД, Repository Pattern
├── models/       # SQLAlchemy модели — описание таблиц
├── schemas/      # Pydantic схемы — контракты API (request/response)
└── core/         # Конфиг, безопасность, зависимости, кастомные исключения
```

### Паттерны

- **Repository Pattern** — сервисы не знают про SQL, репозитории не знают про бизнес-логику
- **Dependency Injection** — FastAPI `Depends()` для сессий БД и авторизации
- **Layered Architecture** — строгое разделение Router → Service → Repository

---

## 🔐 Авторизация

Реализована полноценная система с двумя токенами:

- **Access Token** (30 минут) — JWT, проверяется без обращения к БД
- **Refresh Token** (30 дней) — случайная строка, хранится в БД

При логауте refresh токен удаляется из БД — украденные куки становятся бесполезны.

При повторном логине refresh токен перезаписывается через **UPSERT** (`ON CONFLICT DO UPDATE`) — один активный токен на пользователя.

---

## ⚡ Ключевые технические решения

### Защита от Race Conditions (SELECT FOR UPDATE)
При подтверждении бронирования используется пессимистическая блокировка строки. Два пользователя не могут одновременно забронировать одну комнату на пересекающееся время:

```python
select(Booking).where(Booking.id == booking_id).with_for_update()
```

Лок держится в рамках одной транзакции от проверки до коммита.

### Проверка пересечения временных слотов (Overlap Check)
Сложный SQL-запрос для поиска свободных комнат с учётом уже существующих броней:

```sql
WHERE NOT EXISTS (
    SELECT 1 FROM bookings
    WHERE room_id = rooms.id
    AND status != 'cancelled'
    AND start_time < :end_time
    AND end_time > :start_time
)
```

### Атомарные транзакции
Все связанные операции (создание рефанда + отмена брони) выполняются в одной транзакции. Один `commit` в конце гарантирует атомарность — либо всё, либо ничего.

### Система рефандов
При отмене бронирования владельцем комнаты:
- Брони в ближайшие 3 дня — удаление заблокировано
- Брони через 3+ дней — автоматический рефанд 120% (100% + 20% компенсация)

При отмене бронирования пользователем:
- В день оплаты — полный возврат (100%)
- После — возврат 50%, остальное платформе

### Soft Delete для комнат
Комнаты не удаляются физически — помечаются как `is_deleted=True`. Это сохраняет историю бронирований и целостность данных.

### Динамическая фильтрация комнат
Гибкий поиск через динамически собираемые SQL-фильтры:

```python
# Фильтры накапливаются в список и передаются в and_(*filters)
filters = [base_conditions]
if room_types: filters.append(Room.room_type.in_(room_types))
if capacity:   filters.append(Room.capacity >= capacity)
if cities:     filters.append(Room.city.in_(cities))
```

### Индексы для производительности
Составной индекс на таблице бронирований ускоряет overlap check:

```python
Index("ix_bookings_room_time", "room_id", "start_time", "end_time")
```

---

## 📋 API Endpoints

### Auth
| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/auth/register` | Регистрация |
| POST | `/auth/login` | Вход, получение токенов |
| POST | `/auth/refresh` | Обновление access токена |
| POST | `/auth/logout` | Выход, инвалидация refresh токена |

### Rooms
| Метод | Путь | Описание | Auth |
|-------|------|----------|------|
| POST | `/room/create` | Создать комнату | ✅ |
| GET | `/room/available` | Поиск свободных комнат с фильтрами | — |
| GET | `/room/{room_id}` | Информация о комнате | — |
| PATCH | `/room/update/{room_id}` | Обновить комнату | ✅ Только владелец |
| DELETE | `/room/{room_id}` | Удалить комнату (soft delete) | ✅ Только владелец |
| GET | `/room/delete_preview/{room_id}` | Предпросмотр штрафа перед удалением | — |

### Bookings
| Метод | Путь | Описание | Auth |
|-------|------|----------|------|
| POST | `/booking/create` | Создать бронь (статус: pending) | ✅ |
| GET | `/booking/` | Мои бронирования | ✅ |
| POST | `/booking/confirm/{id}` | Оплатить бронь | ✅ |
| POST | `/booking/cancel/{id}` | Отменить бронь + рефанд | ✅ |
| GET | `/booking/{id}` | Информация о брони | ✅ |

---

## 🗄️ Схема базы данных

```
users
  id, email (unique), first_name, last_name
  hashed_password, is_verified, created_at

rooms
  id, owner_id → users.id
  name, capacity, city, address
  room_type (enum), price_per_hour
  status (enum), description, is_deleted

bookings
  id, user_id → users.id, room_id → rooms.id
  start_time, end_time, total_price
  status (enum: pending/confirmed/cancelled)
  paid_at, created_at
  INDEX (room_id, start_time, end_time)

refresh_tokens
  id, user_id (unique) → users.id
  refresh_token, expires_at

refunds
  id, booking_id → bookings.id
  send_to → users.id, amount, status, created_at
```

---

## 🛠️ Локальный запуск

### Требования
- Python 3.11+
- PostgreSQL 14+

### Установка

```bash
# Клонировать репозиторий
git clone https://github.com/yourusername/booking-service
cd booking-service

# Создать виртуальную среду
python3.11 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Установить зависимости
pip install -r requirements.txt

# Создать .env файл
cp .env.example .env
# Заполнить переменные окружения

# Применить миграции
alembic upgrade head

# Запустить
uvicorn main:app --reload
```

### Переменные окружения (.env)

```env
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/booking_db
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REDIS_URL=redis://localhost:6379
MIN_PRICE=10.00
```

---

## 🗓️ Roadmap (будет доделан до середины мая 2026)

- [x] JWT авторизация (Access + Refresh)
- [x] CRUD для комнат и бронирований
- [x] Race condition защита (SELECT FOR UPDATE)
- [x] Система рефандов и штрафов
- [x] Динамические фильтры и сортировка
- [ ] Redis кеширование
- [ ] Celery задачи (авто-отмена pending броней через 10 минут, email уведомления)
- [ ] Docker Compose
- [ ] CI/CD (GitHub Actions)
- [ ] Деплой на VPS + HTTPS



---

## 👤 Автор

 
GitHub: [github.com/flugeldan](https://github.com/flugeldan)
telegram: @reidalreadytaken
