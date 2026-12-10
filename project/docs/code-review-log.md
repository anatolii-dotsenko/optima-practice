# РЕЄСТР CODE REVIEW ТА РЕФАКТОРИНГУ (ПЗ № 15, 16)

**Проєкт:** Вебсистема онлайн-замовлень у кав’ярні «Optima Coffee» (`optima-practice`)  
**Статичний аналізатор:** `ruff` (`ruff check`, `ruff format --check`)  
**Обсяг перевірки:** `project/backend/app/`, `project/frontend/src/`, `project/backend/requirements.txt`

---

## 1. Результати статичного аналізу та 4-рівневого чекліста Code Review (ПЗ № 15)

Перевірку виконано за пірамідою пріоритетів Code Review (Логіка -> Архітектура -> Безпека й Продуктивність -> Читабельність і Стиль):

| Рівень перевірки | Виявлені зауваження | Локація |
|---|---|---|
| Рівень 1 (Логіка та edge cases) | Ендпоінт `GET /health` повертав фіксований `200 OK` без перевірки доступності БД; очищення кошика виконувалося без підтвердження | `project/backend/app/main.py`, `project/frontend/src/pages/cart.js` |
| Рівень 2 (Архітектура та спостережуваність) | Відсутній централізований HTTP-middleware для структурованого JSON-логування запитів (`INFO`); локальні `import logging` всередині функцій | `project/backend/app/main.py` |
| Рівень 3 (Безпека та відтворюваність) | Відсутні Security Headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), Rate Limiter на `POST /api/v1/auth/login` і lock-файл залежностей | `project/backend/app/main.py`, `project/backend/requirements.txt` |
| Рівень 4 (Читабельність, UX та доступність) | Замість `showToast()` у `admin.js` використовувався блокуючий `alert()`; кнопки `−`/`+`/`✕` не мали `aria-label`; відсутній мобільний брейкпоінт `<= 480px` | `project/frontend/src/pages/*.js`, `project/frontend/src/styles/main.css` |

---

## 2. Сортування зауважень — Triage (ПЗ № 16)

| Група Triage | Критерій | Зауваження з рев’ю | Дія |
|---|---|---|---|
| **I. Must Fix** | Безпека, готовність у продакшені, коректність readiness-проби | Відсутність Rate Limiter на логін, Security Headers, перевірки БД у `/health`, HTTP JSON-логування | Створено задачі `CR-01`–`CR-03` (High), виправлено в Етапі 2 |
| **II. Should Fix** | Відтворюваність середовища, мобільна ергономіка та UX-діалоги | Відсутність `requirements.lock` і `docker-compose.yml`, малі touch-targets `< 44px`, `alert()` замість Toast, відсутні `*` і підсвітка полів | Створено задачі `CR-04`–`CR-06` (Medium), виправлено в Етапі 2 |
| **III. Nitpicking** | Суб’єктивні побажання щодо форматування поза правилами лінтера | Форматування `ruff` уже забезпечено автоматично (`0` помилок у 48 файлах) | Залишено на автоперевірку CI |

---

## 3. Технічні тікети рефакторингу та впровадження (ПЗ № 16)

| Тікет | Назва (Дія + Модуль) | Контекст (Why?) | План змін (What?) | DoD / Статус |
|---|---|---|---|---|
| `CR-01` | Readiness check БД у `main.py` (`GET /health`) | Статична відповідь не виявляє падіння з’єднання з БД при оркестрації контейнерів | Виконувати `db.execute(text("SELECT 1"))` та повертати `503` зі статусом `degraded` у разі помилки | Реалізовано, покрито `test_health_check_verifies_database` |
| `CR-02` | Безпековий захист: `SecurityHeadersMiddleware` + `LoginRateLimitMiddleware` | Захист від brute-force перебору паролів та базових атак clickjacking/MIME-sniffing | Додано `SlidingWindowRateLimiter` (10 спроб / 60 с -> `429`) і заголовки безпеки в `app/core/middleware.py` | Реалізовано, покрито `test_security_headers_present` і `test_login_rate_limiter_blocks_excessive_attempts` |
| `CR-03` | Структуроване HTTP-логування (`RequestLoggingMiddleware`) + очищення `main.py` | Потрібне аудітоване логування кожного запиту без витоку токенів/паролів; усунено локальні `import logging` | Додано `RequestLoggingMiddleware` (`method`, `path`, `client_ip`, `status_code`, `duration_ms`) через `app.http` | Реалізовано, покрито `test_request_logging_middleware_emits_structured_context` |
| `CR-04` | Фіксація залежностей та єдиний `docker-compose.yml` | Усунення розбіжностей середовища («Works on My Machine») | Згенеровано `project/backend/requirements.lock` і додано кореневий `docker-compose.yml` (`db` + `app`) | Реалізовано |
| `CR-05` | Мобільна адаптивність та `aria-label` (`main.css`, `menu.js`, `cart.js`) | На 375 px навігація й кошик стискалися, кнопки `28–30 px` порушували Закон Фітса | Додано `@media (max-width: 480px)`, збільшено `.btn-qty`/`.btn-qty-card` до `44×44 px` на `<= 768px`, додано `aria-label` | Реалізовано |
| `CR-06` | UX-зворотний зв’язок: `toast.js`, підсвітка помилок і підтвердження очищення кошика | Блокуючі `alert()` і відсутність візуальної індикації порушували 5 евристик Нільсена | Додано `components/toast.js`, `*` + `.input-error` у `login.js`/`register.js`, `confirm()` перед `clearCart()` | Реалізовано |
