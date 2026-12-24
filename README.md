# Optima Coffee — Вебсистема онлайн-замовлень (Release 2.0)

[![CI Pipeline](https://github.com/anatolii-dotsenko/optima-practice/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/anatolii-dotsenko/optima-practice/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.128-009688?logo=fastapi)
![AWS EC2](https://img.shields.io/badge/AWS_EC2-eu--north--1-FF9900?logo=amazonaws)
![Tests](https://img.shields.io/badge/pytest-54%2F54%20passed-brightgreen)
![Coverage](https://img.shields.io/badge/coverage-89%25-brightgreen)
![SCA](https://img.shields.io/badge/pip--audit-Grade_B-green)

**«Технологічна практика. Ч. 2»** — модернізація, навантажувальне тестування та CI/CD на AWS (ТОВ «ФК «Оптіма», група КН-44, студент Доценко Анатолій Віталійович).  
Стан **Ч. 1** збережено в гілці [`p1-stable`](https://github.com/anatolii-dotsenko/optima-practice/tree/p1-stable); актуальний **Release 2.0 (Ч. 2)** — у гілках `main` та `rc`.

---

## ⚡ Швидкий старт (1–2 хв)

### Варіант A. Відкрити живий стенд AWS EC2 (~15 с)
1. Перейдіть на [http://16.171.13.85:8000/](http://16.171.13.85:8000/).
2. Перевірте здоров'я БД: [http://16.171.13.85:8000/health](http://16.171.13.85:8000/health) (`status: ok`, `database: connected`).
3. Відкрийте Swagger UI: [http://16.171.13.85:8000/api/v1/docs](http://16.171.13.85:8000/api/v1/docs).
4. На сторінці `#/login` натисніть 1-клік кнопку демо-входу:
   - **Бариста / Адмін:** `barista@optima.coffee` / `barista123`
   - **Гість (Клієнт):** `customer@optima.coffee` / `customer123`

### Варіант B. Запустити локально в Docker (~1 хв)
```bash
docker build -t optima-practice .
docker run -d -p 8000:8000 --name optima-practice optima-practice
curl http://localhost:8000/health
```
Або однією командою через кореневий Compose:
```bash
docker compose up --build
```

---

## 🎯 Що виконано у Ч. 2 (Було → Стало)

| Напрям | Було (MVP, Ч. 1) | Стало (Release 2.0, Ч. 2) |
| :--- | :--- | :--- |
| **Тести та покриття** | `50` тестів | **`54 passed` (`14.16 s`), `89 %` coverage (`994` stmts), `ruff` `0` помилок** |
| **Навантаження (Locust)** | Не вимірювалось | **`311.02 req/s` (200u), `p95 = 18 ms` (50u), `0.00 %` fail (`6 069` reqs)** |
| **Безпека та логування** | Без rate limit / headers | **`10 req / 60 s` (`429`), 4 HTTP headers, JSON-логи (`0` `print()`/`console.log`), SCA Grade B (`0` CVE у core), `4/4` DAST** |
| **Healthcheck та UX** | Статичний `/health`, дрібні кнопки | **Реальний `SELECT 1` (`200`/`503`), mobile `>= 44×44 px`, `toast.js`, `requirements.lock` (`44` рядки)** |
| **Звітність і захист** | Чернетка Ч. 1 | **4 `.docx` за ДСТУ (`validate_report.py --strict`: `0` err / `0` warn), 9-слайдова презентація + 8-хв сценарій + 10 FAQ** |

### Статус етапів Ч. 2 та гілок Git
- **Етап 1 (ПЗ № 4–14):** Аудит MVP (`88.0 %`), MoSCoW-беклог (`34 SP`) та Master Plan — `✅ Виконано`
- **Етап 2 (ПЗ № 15–26):** Middleware безпеки, `/health`, UX `>= 44 px`, `requirements.lock`, `CR-01`..`CR-06` — `✅ Виконано`
- **Етап 3 (ПЗ № 18–25):** Pytest (`89 %`), Locust (`311.02 req/s`), SCA `pip-audit` (Grade **B**) + DAST (`4/4`) — `✅ Виконано`
- **Етап 4 (ПЗ № 14, 21, 28, 32):** Автогенерація 4 `.docx` звітів ДСТУ 3008:2015 (`0` помилок валідації) — `✅ Виконано`
- **Етап 5 (ПЗ № 29–31):** 9-слайдовий PDF 16:9, 8-хв сценарій виступу, 10 Q&A та Live Demo протокол — `✅ Виконано`

---

## 🏛 Архітектура запиту (Release 2.0)

```text
SPA Клієнт (toast.js, >= 44px)
  │
  ▼
CORSMiddleware ─▶ SecurityHeadersMiddleware ─▶ RequestLoggingMiddleware ─▶ LoginRateLimitMiddleware
                                                                                  │
                                                                                  ▼
                                          FastAPI Routers ─▶ Services ─▶ Repositories ─▶ SQLite / PostgreSQL
```

1. `api -> services -> repositories -> database` — прямий зв'язок без перескакування шарів.
2. `services/` не імпортує FastAPI/Starlette і містить чисту бізнес-логіку.
3. `repositories/` — єдине місце побудови SQL-запитів; ORM-моделі трансформуються у Pydantic DTO.
4. `GET /health` виконує реальний `SELECT 1` (`200 ok` або `503 degraded`).

---

## 🚀 Інструкції з запуску та CI/CD

### Варіант 1. CI/CD деплой на AWS EC2 (~3–4 хв)
1. **Тригер:** `push` у гілку `rc` або `main` (без `[skip ci]`) запускає [`.github/workflows/ci.yml`](.github/workflows/ci.yml).
2. **Пайплайн:** `backend-checks` (ruff + pytest + OpenAPI) → `build-and-push` (Docker Hub) + `terraform-apply` (`infra/`) → `deploy` (SSH + `curl /health`).
3. **Параметри AWS (`infra/`):** регіон `eu-north-1`, `ami-0705384c0b33c194c`, `t3.micro`, ключ `devops-key`.
4. **Необхідні GitHub Secrets:** `DOCKER_USERNAME`, `DOCKER_TOKEN`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `EC2_SSH_KEY_B64`.
5. **Змінні середовища:** `ENVIRONMENT` (`production`), `DATABASE_URL` (за замовчуванням `sqlite:////home/appuser/coffeeshop.db`), `LOGIN_RATE_LIMIT_MAX_REQUESTS` (`10`), `LOGIN_RATE_LIMIT_WINDOW_SECONDS` (`60`).

### Варіант 2. Локальний Docker (~1 хв)
1. Зберіть образ: `docker build -t optima-practice .`
2. Запустіть контейнер: `docker run -d -p 8000:8000 --name optima-practice optima-practice`
3. Зупинка та очищення: `docker stop optima-practice && docker rm optima-practice`

### Варіант 3. Локальна розробка та перевірки (~2 хв)
```bash
cd project/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.lock pytest pytest-cov ruff locust pip-audit

PYTHONPATH=. python -m pytest tests --cov=app --cov-report=term-missing -v
ruff check . && ruff format --check .
uvicorn app.main:app --reload --port 8000
```
- **Навантажувальний тест:** `PYTHONPATH=. python -m locust -f locustfile.py --headless -u 50 -r 10 -t 15s --host http://127.0.0.1:8000`
- **Генерація звітів ДСТУ (`.docx` у `artifacts/reports/`):** `python3 project/report-spec/tools/generate_part2_reports.py`

<details>
<summary>Варіант 4 (Архів Ч. 1): Podman Compose з PostgreSQL та Google Cloud Run (DEPRECATED)</summary>

1. **Podman Compose (PostgreSQL 16):**
   ```bash
   cd project && cp .env.example .env
   podman-compose -f deploy/podman-compose.yml up -d
   ```
2. **Google Cloud Run (DEPRECATED / TODO REFACTORING):** історичний сценарій Sprint 3 описано в [`project/docs/cloud-run-deployment.md`](project/docs/cloud-run-deployment.md); актуальний продакшн — AWS EC2 (Варіант 1).

</details>

---

## 📚 Документація проєкту

*(Згенеровані `.docx` та `.pdf` артефакти зберігаються локально в `artifacts/`, яка виключена через [`.gitignore`](.gitignore)).*

### Документи Ч. 2 (Планування, рев'ю та захист)
- [Master Plan Ч. 2](project/docs/part2-master-plan.md)
- [Improvement Charter (ПЗ № 4)](project/docs/pz04-improvement-charter.md)
- [Журнал Code Review (CR-01..CR-06)](project/docs/code-review-log.md)
- [План презентації (9 слайдів)](project/docs/presentation-outline.md)
- [Сценарій виступу, 10 FAQ і Live Demo](project/docs/defense-script-and-faq.md)

### Протоколи якості, безпеки та ДСТУ-генератор
- [Протокол тестування (54/54, 89 %)](project/docs/test-report.md)
- [Звіт навантаження Locust (311.02 req/s)](project/docs/stress-test-report.md)
- [Звіт безпеки SCA + DAST (Grade B)](project/docs/security-report.md)
- [Докази структурованого логування](project/docs/logging-evidence.md)
- [Генератор звітів ДСТУ 3008:2015](project/report-spec/tools/generate_part2_reports.py)

### Базова документація Ч. 1
- [Технічне завдання (ТЗ)](project/docs/technical-specification.md)
- [Архітектурні діаграми](project/docs/diagrams.md)
- [Посібник користувача та бариста](project/docs/user-manual.md)
- [Журнал дефектів](project/docs/defect-log.md)
- [Документація REST API (OpenAPI 3.1)](project/docs/api/README.md) · [Звіт Ч. 1 (Google Docs)](https://docs.google.com/document/d/1Cs6HnUGZj_0T1uJMkrIG5QCZNgycH28b9k-fGj9Tzh8/edit?usp=sharing)

<details>
<summary>Архітектурні рішення (ADR-0001 — ADR-0010) та структура репозиторію</summary>

- [ADR-0001: Трирівнева архітектура](project/docs/adr/0001-three-tier-architecture.md)
- [ADR-0002: Вибір FastAPI](project/docs/adr/0002-fastapi-backend-framework.md)
- [ADR-0003: Відтермінування Go Edge Service](project/docs/adr/0003-deferring-secondary-go-edge-service.md)
- [ADR-0004: Стратегія персистентності PostgreSQL](project/docs/adr/0004-postgresql-and-persistence-strategy.md)
- [ADR-0005: Автентифікація JWT та хешування паролів](project/docs/adr/0005-jwt-auth-and-password-hashing.md)
- [ADR-0006: Скінченний автомат життєвого циклу замовлень](project/docs/adr/0006-order-state-machine-and-lifecycle.md)
- [ADR-0007: Серверний розрахунок цін та валідація кошика](project/docs/adr/0007-server-side-price-calculation-and-cart-validation.md)
- [ADR-0008: Розмежування ролей та адміністративні межі (RBAC)](project/docs/adr/0008-role-based-access-control-and-administrative-boundaries.md)
- [ADR-0009: Автоматизований CI/CD конвеєр (GitHub Actions, Docker Hub, Terraform, AWS EC2)](project/docs/adr/0009-automated-ci-cd-pipeline-with-github-actions-docker-hub-and-terraform.md)
- [ADR-0010: Дуальна стратегія баз даних та автономний SQLite runtime](project/docs/adr/0010-dual-database-strategy-and-zero-config-sqlite-runtime.md)

```text
optima-practice/
├── .github/workflows/ci.yml     # CI/CD: ruff, pytest, Docker Hub, Terraform, EC2 deploy
├── infra/                       # Terraform (eu-north-1, t3.micro, security group)
├── Dockerfile                   # Multi-stage образ (FastAPI + SPA на порту 8000)
├── docker-compose.yml           # Локальний запуск однією командою
├── project/
│   ├── backend/                 # FastAPI, middleware.py, tests/ (54), locustfile.py, requirements.lock
│   ├── frontend/                # Vanilla JS SPA, toast.js, адаптивний UI (>= 44 px)
│   ├── docs/                    # Документація Ч. 1 + Ч. 2, ADR-0001..0010, OpenAPI 3.1
│   └── report-spec/tools/       # Генератор і строгий валідатор звітів ДСТУ 3008:2015
└── README.md                    # Цей файл
```

</details>
tmp
