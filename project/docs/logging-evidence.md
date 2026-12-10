# ПІДТВЕРДЖЕННЯ СТРУКТУРОВАНОГО ЛОГУВАННЯ (ПЗ № 25)

**Проєкт:** Вебсистема онлайн-замовлень у кав’ярні «Optima Coffee» (`optima-practice`)  
**Модулі реалізації:** [`project/backend/app/core/logging.py`](../backend/app/core/logging.py), [`project/backend/app/core/middleware.py`](../backend/app/core/middleware.py)  
**Дата перевірки:** 10.12.2026

---

## 1. Аудит кодової бази на неструктурований вивід

- Перевірка по `project/backend/app/` та `project/frontend/src/` підтвердила **`0` викликів** `console.log()` та `print()` у робочому коді.
- Усі серверні події виводяться в `stdout` у форматі **JSON** через `JSONFormatter` із часовою міткою UTC ISO-8601 (`timestamp`), рівнем (`level`), джерелом (`logger`), повідомленням (`message`) та структурованим об’єктом `context`.
- Ключі конфіденційних даних (`FORBIDDEN_LOG_KEYS = {"password", "token", "access_token", "secret", "authorization"}`) автоматично маскуються як `[REDACTED]`; тіла запитів та заголовки `Authorization` до HTTP-логів не потрапляють.

---

## 2. Реальні зафіксовані логи (локальний стенд, `127.0.0.1:18000`)

Під час перевірки було виконано 4 тестові HTTP-запити: штатний `GET /health`, провокація помилки `GET /api/v1/menu/items/999999` (`404`), надсилання битого JSON на `POST /api/v1/auth/register` (`422`) та неавторизований доступ до `GET /api/v1/orders/admin` (`401`).

**Фрагмент реального виводу консолі сервера:**

```json
{"timestamp": "2026-12-10T22:18:38.182483+00:00", "level": "INFO", "logger": "coffee_shop.seed", "message": "Seeding initial coffee shop catalog and users..."}
{"timestamp": "2026-12-10T22:18:38.427823+00:00", "level": "INFO", "logger": "coffee_shop.seed", "message": "Demo barista user created: barista@optima.coffee"}
{"timestamp": "2026-12-10T22:18:38.979072+00:00", "level": "INFO", "logger": "app.http", "message": "HTTP request processed", "context": {"method": "GET", "path": "/health", "client_ip": "127.0.0.1", "status_code": 200, "duration_ms": 0.93}}
{"timestamp": "2026-12-10T22:18:38.994947+00:00", "level": "WARNING", "logger": "app.http", "message": "HTTP request failed with client error", "context": {"method": "GET", "path": "/api/v1/menu/items/999999", "client_ip": "127.0.0.1", "status_code": 404, "duration_ms": 4.23}}
{"timestamp": "2026-12-10T22:18:39.008021+00:00", "level": "WARNING", "logger": "app.http", "message": "HTTP request failed with client error", "context": {"method": "POST", "path": "/api/v1/auth/register", "client_ip": "127.0.0.1", "status_code": 422, "duration_ms": 1.74}}
{"timestamp": "2026-12-10T22:18:39.019947+00:00", "level": "WARNING", "logger": "app.http", "message": "HTTP request failed with client error", "context": {"method": "GET", "path": "/api/v1/orders/admin", "client_ip": "127.0.0.1", "status_code": 401, "duration_ms": 1.81}}
```

---

## 3. Автоматизована перевірка логування

Поведінка `RequestLoggingMiddleware` зафіксована інтеграційним тестом `test_request_logging_middleware_emits_structured_context` у [`test_middleware_and_health.py`](../backend/tests/integration/test_middleware_and_health.py), який перевіряє наявність `method`, `path`, `status_code` і `duration_ms` у записі логера `app.http`.
