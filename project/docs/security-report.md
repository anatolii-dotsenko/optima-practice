# ЗВІТ ПРО ОЦІНКУ ВРАЗЛИВОСТЕЙ ТА БЕЗПЕКИ (SECURITY REPORT, ПЗ № 18)

**Проєкт:** Вебсистема онлайн-замовлень у кав’ярні «Optima Coffee» (`optima-practice`)  
**Дата перевірки:** 10.12.2026  
**Інструменти:** `pip-audit 2.9.0` (SCA по `project/backend/requirements.txt`), інтеграційні та live-проби DAST (`curl`, `pytest`)

---

## I. Executive Summary (Для керівника)

- **Загальна оцінка безпеки:** **B (Добре, потребує планового оновлення окремих Python-залежностей)**
  - Захист периметра API та контролю доступу реалізовано надійно: RBAC, JWT, bcrypt, `SecurityHeadersMiddleware`, `LoginRateLimitMiddleware`, валідація DTO (`422` на битому JSON), маскування секретів у логах (`0` критичних прогалин DAST).
  - У транзитивних і допоміжних пакетах `requirements.txt` сканер `pip-audit` виявив відомі CVE, що мають опубліковані патчі в мінорних/патчевих версіях.
- **Зведена статистика `pip-audit` по `project/backend/requirements.txt`:**
  - **Вразливі пакети:** `6` (`python-multipart`, `starlette`, `anyio`, `dnspython`, `python-dotenv`, `pytest` як dev-залежність) — усього **17 записів CVE/PYSEC/GHSA**.
  - **Пакети з 0 CVE:** `fastapi 0.128.8`, `uvicorn 0.39.0`, `pydantic 2.13.5`, `sqlalchemy 2.0.59`, `pyjwt 2.15.1`, `bcrypt 4.3.0`, `psycopg2-binary 2.9.12`, `alembic 1.16.5`, `email-validator 2.3.0`.
- **Зведена статистика DAST / API Security перевірок:** **0 відкритих проблем** (усі 4 контрольні перевірки пройдено успішно).

---

## II. Деталізація результатів SCA (`pip-audit -r project/backend/requirements.txt`)

### 1. `python-multipart` (`0.0.20`) — 6 CVE
- **Ідентифікатори:** `CVE-2026-24486` (Path Traversal при `UPLOAD_DIR` + `UPLOAD_KEEP_FILENAME=True`), `CVE-2026-40347`, `CVE-2026-53538`, `CVE-2026-53539`, `CVE-2026-53540`, `CVE-2026-42561` (DoS при парсингу `multipart/form-data`).
- **Рівень ризику для проєкту:** Medium (у поточній конфігурації `optima-practice` не використовує завантаження файлів на диск і `UPLOAD_KEEP_FILENAME=True`, API приймає виключно JSON).
- **Доказ (PoC, фрагмент виводу `pip-audit`):**
  ```text
  python-multipart==0.0.20:
    - PYSEC-2026-1852 | aliases=['GHSA-wp53-j4wj-2cfg', 'CVE-2026-24486'] | fix=['0.0.22']
    - PYSEC-2026-3040 | aliases=['CVE-2026-53540', 'GHSA-v9pg-7xvm-68hf'] | fix=['0.0.31']
  ```
- **Рекомендація (Remediation):** оновити `python-multipart>=0.0.31` у `requirements.txt` і перегенерувати `requirements.lock`.

### 2. `starlette` (`0.49.3`) — 5 CVE
- **Ідентифікатори:** `CVE-2026-48710`, `CVE-2026-54283`, `CVE-2026-54282`, `CVE-2026-48818`, `CVE-2026-48817`.
- **Рівень ризику:** High (транзитивна залежність FastAPI).
- **Доказ (PoC):**
  ```text
  starlette==0.49.3:
    - PYSEC-2026-161  | aliases=['X41-2026-002', 'GHSA-86qp-5c8j-p5mr', 'CVE-2026-48710'] | fix=['1.0.1']
    - PYSEC-2026-249  | aliases=['GHSA-82w8-qh3p-5jfq', 'CVE-2026-54283'] | fix=['1.3.1']
  ```
- **Рекомендація (Remediation):** оновити `fastapi` до версії, сумісної зі `starlette>=1.3.1`, у наступному релізі.

### 3. `anyio` (`4.12.1`) — 2 CVE
- **Ідентифікатори:** `CVE-2026-63374` (`TLSStream` IDNA), `CVE-2026-64847` (переповнення `stderr` у process-pool воркерах).
- **Рівень ризику:** Low (проєкт не використовує `anyio.to_process` чи низькорівневий `TLSStream`).
- **Рекомендація (Remediation):** оновити `anyio>=4.14.2`.

### 4. `dnspython` (`2.7.0`) — 2 CVE
- **Ідентифікатори:** `CVE-2026-114605`, `CVE-2026-128089` (надмірне споживання CPU/RAM при парсингу DNS-повідомлень або zonefile).
- **Рівень ризику:** Low (транзитивна залежність `email-validator`, використовується лише перевірка формату email без завантаження зовнішніх zonefile).
- **Рекомендація (Remediation):** оновити `dnspython>=2.9.2`.

### 5. `python-dotenv` (`1.2.1`) — 1 CVE
- **Ідентифікатор:** `CVE-2026-28684` (`set_key()`/`unset_key()` слідують symlink-посиланням).
- **Рівень ризику:** Low (застосунок лише читає змінні середовища, `set_key()` не викликається).
- **Рекомендація (Remediation):** оновити `python-dotenv>=1.2.2`.

### 6. `pytest` (`8.4.2`, dev-залежність) — 1 CVE
- **Ідентифікатор:** `CVE-2025-71176` (`PYSEC-2026-1845`).
- **Рівень ризику:** Low (використовується лише під час локального та CI-тестування, не входить у runtime-образ контейнера).
- **Рекомендація (Remediation):** оновити `pytest>=9.0.3`.

---

## III. Результати динамічної перевірки (DAST / API Probes)

| Перевірка | Вхідний вплив / Запит | Фактичний результат | Статус |
|---|---|---|---|
| **Security Headers** | `GET /health` | Присутні `x-content-type-options: nosniff`, `x-frame-options: DENY`, `referrer-policy: strict-origin-when-cross-origin`, `permissions-policy: geolocation=(), microphone=(), camera=()` | **Пройдено** |
| **Стійкість до битого JSON** | `POST /api/v1/auth/register` з тілом `{broken-json` | Код `422`, структурована відповідь `{"code":"validation_failed",...}`, сервер не впав | **Пройдено** |
| **Захист RBAC адмін-роута** | `GET /api/v1/orders/admin` без токена | Код `401`, `{"code":"unauthorized","message":"Missing authentication token"}` | **Пройдено** |
| **Захист від перебору паролів** | 11-й поспіль невірний `POST /api/v1/auth/login` | Код `429 Too Many Requests`, `code: rate_limit_exceeded`, заголовок `Retry-After` (підтверджено `pytest`) | **Пройдено** |

**Доказ (PoC живого `curl` на `http://127.0.0.1:18000/health`):**

```text
HTTP/1.1 200 OK
content-type: application/json
x-content-type-options: nosniff
x-frame-options: DENY
referrer-policy: strict-origin-when-cross-origin
permissions-policy: geolocation=(), microphone=(), camera=()

{"status":"ok","database":"connected","service":"Coffee Shop Online Ordering API","version":"1.0.0"}
```
