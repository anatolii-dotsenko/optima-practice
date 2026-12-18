#!/usr/bin/env python3
"""Generate DSTU 3008:2015 reports (.docx) for Part 2 practical sessions (PZ-14, PZ-21, PZ-28, PZ-32).

Reuses ReportBuilder from generate_report.py so all formatting matches spec/style-profile.yaml
and passes tools/validate_report.py --strict with zero errors and zero warnings.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Mm, Pt

TOOLS_DIR = Path(__file__).resolve().parent
ARTIFACTS_DIR = TOOLS_DIR.parents[2] / "artifacts" / "reports"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from generate_report import ReportBuilder


class Counter:
    """Mutable sequential counter for continuous table numbering across sections."""

    def __init__(self, start: int = 1) -> None:
        self.value = start

    def next(self) -> int:
        current = self.value
        self.value += 1
        return current


def add_code_block(b: ReportBuilder, code: str) -> None:
    """Insert a code/log listing using DSTU-compliant Times New Roman 12pt without indent."""
    p = b.doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = None
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(code)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    run.font.italic = False


def add_reference_paragraph(b: ReportBuilder, text: str) -> None:
    """Insert a justified reference entry with 1.25 cm first-line indent."""
    p = b.doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(1.25)
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)
    run.font.italic = False


def add_title_page(b: ReportBuilder, subtitle: str, work_title: str) -> None:
    """Render standard college title page matching official template without page number."""
    b.add_centered_paragraph("ТОВАРИСТВО З ОБМЕЖЕНОЮ ВІДПОВІДАЛЬНІСТЮ", bold=True)
    b.add_centered_paragraph("«ФАХОВИЙ ПЕРЕДВИЩИЙ КОЛЕДЖ «ОПТІМА»", bold=True)
    b.add_centered_paragraph(
        "Циклова комісія інформаційних технологій та фізико-математичних дисциплін"
    )

    for _ in range(3):
        b.doc.add_paragraph().paragraph_format.line_spacing = 1.5

    b.add_centered_paragraph(work_title, bold=True)
    b.add_centered_paragraph(
        "«Навчальна практика зі створення програмних продуктів. Ч. 2»", bold=True
    )
    b.add_centered_paragraph(subtitle)
    b.add_centered_paragraph(
        "на тему: «Вебсистема онлайн-замовлень у кав'ярні «Optima Coffee»»"
    )
    b.add_centered_paragraph("Здобувача освіти 4 курсу групи КН-44")
    b.add_centered_paragraph("спеціальності 122 «Комп’ютерні науки»")
    b.add_centered_paragraph("Доценка Анатолія Віталійовича")

    for _ in range(2):
        b.doc.add_paragraph().paragraph_format.line_spacing = 1.5

    p_sup = b.doc.add_paragraph()
    p_sup.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_sup.paragraph_format.first_line_indent = None
    p_sup.paragraph_format.line_spacing = 1.5
    r_sup = p_sup.add_run(
        "Керівник практики від ТОВ «ФАХОВИЙ ПЕРЕДВИЩИЙ КОЛЕДЖ «ОПТІМА»\n"
        "___________                  Віталій Толстунов\n"
        "(підпис)                        (ім’я, прізвище викладача)\n\n"
        "Термін практики: з 30.11.2026 року по 24.12.2026 року"
    )
    r_sup.font.name = "Times New Roman"
    r_sup.font.size = Pt(14)
    r_sup.font.italic = False

    for _ in range(2):
        b.doc.add_paragraph().paragraph_format.line_spacing = 1.5

    b.add_centered_paragraph("Київ 2026")


def add_abbreviations_section(b: ReportBuilder) -> None:
    """Render unnumbered abbreviations list."""
    b.add_heading_1(
        "ПЕРЕЛІК УМОВНИХ ПОЗНАЧЕНЬ, СИМВОЛІВ, ОДИНИЦЬ, СКОРОЧЕНЬ І ТЕРМІНІВ",
        page_break=True,
    )
    items = [
        "ADR (Architecture Decision Record) — запис архітектурного рішення проєкту;",
        "API (Application Programming Interface) — прикладний програмний інтерфейс;",
        "CI/CD — безперервна інтеграція та безперервне розгортання програмного забезпечення;",
        "CVE (Common Vulnerabilities and Exposures) — відкритий реєстр відомих вразливостей;",
        "DAST (Dynamic Application Security Testing) — динамічне тестування безпеки застосунку;",
        "DoD (Definition of Done) — формалізовані критерії завершеності задачі;",
        "JWT (JSON Web Token) — компактний стандарт передачі даних авторизації;",
        "KPI (Key Performance Indicators) — ключові показники ефективності;",
        "MVP (Minimum Viable Product) — мінімально життєздатний продукт;",
        "RBAC (Role-Based Access Control) — розмежування доступу на основі ролей;",
        "RPS (Requests Per Second) — кількість HTTP-запитів, оброблених сервером за секунду;",
        "SCA (Software Composition Analysis) — аналіз вразливостей сторонніх бібліотек.",
    ]
    for item in items:
        b.add_body_paragraph(item)


def add_section_1_audit_and_plan(
    b: ReportBuilder, tbl: Counter, cite_offset: int = 0
) -> None:
    """Render Section 1 (Part 1: MVP Audit, UX/UI Audit, KPI, Backlog, Roadmap)."""
    c1 = cite_offset + 1
    c2 = cite_offset + 2
    c3 = cite_offset + 3
    c4 = cite_offset + 4

    b.add_heading_1(
        "1 АНАЛІЗ ПОТОЧНОЇ РЕАЛІЗАЦІЇ MVP ТА ПРОЄКТ ДООПРАЦЮВАННЯ", page_break=True
    )

    b.add_heading_2("1.1 Аналіз відповідності концепції та цільовій аудиторії")
    b.add_body_paragraph(
        f"На етапі оцінки результатів першої частини технологічної практики було виконано порівняння "
        f"зафіксованого технічного завдання [{c1}] із фактично реалізованим мінімально життєздатним "
        f"продуктом (MVP v1.0.0) системи онлайн-замовлень кав'ярні «Optima Coffee» за методикою Gap Analysis. "
        f"Результати перевірки кожної функціональної вимоги наведено у таблиці {tbl.value}."
    )

    t_gap = tbl.next()
    b.add_table_caption(
        t_gap,
        "Матриця відповідності реалізації функціональних вимог MVP (Gap Analysis)",
    )
    b.add_table(
        headers=[
            "ID та функція (з ТЗ)",
            "Категорія",
            "Статус (%)",
            "Причина відхилення / Коментар",
        ],
        rows=[
            [
                "FR-01 Реєстрація (email, пароль, bcrypt, автовхід)",
                "Core",
                "90 % (Partial)",
                "Реєстрація та bcrypt працюють; після реєстрації перехід на #/login; поле phone відсутнє",
            ],
            [
                "FR-02 Вхід у систему (JWT Bearer)",
                "Core",
                "100 % (Done)",
                "Реалізовано без відхилень",
            ],
            [
                "FR-03 Каталог меню з категоріями та цінами",
                "Core",
                "90 % (Partial)",
                "Категорії, пошук і фото працюють; поле allergens не додано до моделі MenuItem",
            ],
            [
                "FR-04 Інтерактивний кошик (+/-)",
                "Core",
                "100 % (Done)",
                "Реалізовано без відхилень (BUG-01 закрито)",
            ],
            [
                "FR-05 Оформлення замовлення з часом самовивозу",
                "Core",
                "85 % (Partial)",
                "Замовлення і notes працюють; виділене поле pickup_time відсутнє в моделі Order",
            ],
            [
                "FR-06 Відстеження статусу замовлення",
                "Support",
                "75 % (Partial)",
                "Статуси показуються у профілі, але без автоматичного фонового опитування сервера",
            ],
            [
                "FR-07 Стоп-лист страв адміністратором",
                "Core",
                "100 % (Done)",
                "Реалізовано без відхилень (BUG-03 закрито)",
            ],
            [
                "FR-08 Панель і черга замовлень бариста (RBAC)",
                "Core",
                "100 % (Done)",
                "Додано також 1-click демо-вхід бариста",
            ],
            [
                "Поза ТЗ: Docker/AWS CI/CD та Dual DB (SQLite/PostgreSQL)",
                "Infra",
                "100 % (Done)",
                "Додано для автоматизованого розгортання в AWS EC2 (Terraform + GitHub Actions)",
            ],
        ],
    )

    b.add_body_paragraph(
        "Аналіз розриву показав, що функціональне ядро системи реалізовано на 90–100 %, а незначні "
        "відхилення стосуються виключно другорядних полів моделей та фонового оновлення черги, які були "
        "свідомо перенесені на наступний етап заради архітектурної надійності та хмарного розгортання."
    )
    b.add_body_paragraph(
        "Для оцінки відповідності цільовій аудиторії (TA Fit) проведено тестування сценаріїв очима "
        "персони гостя «Олексій, 26 років» (швидке замовлення зі смартфона на ходу) та персони бариста "
        "«Марія, 22 роки». Виявлено три основні бар'єри: малий розмір сенсорних кнопок кількості у меню "
        "та кошику (28–30 px замість мінімуму 44×44 px за законом Фітса), відсутність окремого мобільного "
        "брейкпоінта для екранів шириною до 480 px і відсутність миттєвих спливаючих сповіщень (Toast) "
        "після дій бариста. За підсумками аналізу обрано стратегію розвитку Persevere (продовжувати "
        "розвиток продукту без зміни концепції) з фокусом другої частини практики на безпеці, "
        "спостережуваності, тестуванні та мобільній ергономіці."
    )
    b.add_body_paragraph(
        "Зафіксовано вихідну точку проєкту (Baseline v1.0.0): до активу проєкту віднесено робочий "
        "репозиторій із 50 тестами pytest, конфігурації Terraform та CI/CD на AWS EC2; до реєстру "
        "відкладених вимог за межі навчального проєкту віднесено онлайн-еквайринг, інтеграцію ПРРО, "
        "Telegram-бот та WebSocket-сповіщення."
    )

    b.add_heading_2("1.2 Карта здоров'я проєкту та зважений відсоток завершеності")
    b.add_body_paragraph(
        "З метою формування об'єктивної оцінки готовності MVP застосовано методику зваженої оцінки "
        "(Weighted Scoring), де ядру функціональності (Core) присвоєно 50 % ваги, важливим модулям (Major) "
        "— 30 %, а додатковим нефункціональним аспектам (Minor) — 20 %. За наявним реєстром дефектів на "
        "старті етапу зафіксовано 0 блокуючих та 0 критичних багів (BUG-01, BUG-02, BUG-03 закрито раніше), "
        f"50 із 50 успішних тестів та 0 зауважень лінтера ruff. Розрахунок зваженої завершеності наведено у таблиці {tbl.value}."
    )

    t_weight = tbl.next()
    b.add_table_caption(
        t_weight, "Зважена оцінка завершеності базової версії MVP (Weighted Scoring)"
    )
    b.add_table(
        headers=["Група вимог", "Категорія", "Вага (%)", "Коефіцієнт", "Внесок (%)"],
        rows=[
            ["FR-01 + FR-02 Реєстрація та JWT-вхід", "Core", "15", "0,9", "13,5"],
            ["FR-03 Каталог меню і фільтрація", "Core", "15", "0,9", "13,5"],
            ["FR-04 + FR-05 Кошик і створення замовлення", "Core", "20", "0,9", "18,0"],
            [
                "FR-07 + FR-08 Панель бариста, стоп-лист і RBAC",
                "Major",
                "20",
                "1,0",
                "20,0",
            ],
            ["FR-06 Відстеження статусу замовлення", "Major", "10", "0,8", "8,0"],
            ["NFR-04 Адаптивність та UX/UI-ергономіка", "Minor", "10", "0,7", "7,0"],
            [
                "NFR-01/02/03/05 Безпека, тести, CI/CD, Docker",
                "Minor",
                "10",
                "0,8",
                "8,0",
            ],
            ["Разом", "—", "100", "—", "88,0"],
        ],
    )

    b.add_body_paragraph(
        "Підсумкова оцінка завершеності MVP на момент входу в другу частину практики становить 88,0 %, "
        "що відповідає статусу Beta і потребує цільового доопрацювання механізмів безпеки, мобільної "
        "адаптивності, логування та навантажувальних перевірок."
    )

    b.add_heading_2("1.3 Функціональний та візуальний аудит UX/UI")
    b.add_body_paragraph(
        f"Під час аудиту інтерфейсу застосовано п'ять базових евристик Якоба Нільсена [{c2}] та перевірку "
        "адаптивності на контрольних роздільних здатностях. Перевірка безпосередньо в коді клієнта "
        "(файли main.css, login.js, register.js, cart.js, admin.js) виявила конкретні UX/UI-дефекти, "
        f"систематизовані та переведені у технічні CSS-вимоги у таблиці {tbl.value}. Скриншоти візуального "
        "огляду в Chrome DevTools (iPhone SE 375×667, iPad Air 820×1180, Full HD 1920×1080) підлягають "
        "ручному додаванню до фінального екземпляра звіту."
    )

    t_ux = tbl.next()
    b.add_table_caption(t_ux, "Реєстр UX/UI-дефектів та технічних вимог до виправлення")
    b.add_table(
        headers=["Локація", "Виявлена проблема", "Технічна вимога (Spec)", "Пріоритет"],
        rows=[
            [
                "main.css (.navbar, .nav-links)",
                "На ширині 375 px посилання навігації стискаються без переносу",
                "У @media (max-width: 480px) задати flex-wrap: wrap та зменшені відступи",
                "Critical UI",
            ],
            [
                "main.css (.cart-item)",
                "Тісне розташування елементів товару в кошику на ширині до 480 px",
                "Задати .cart-item { flex-wrap: wrap } і .cart-item-info { flex-basis: 100% }",
                "Critical UI",
            ],
            [
                "main.css (.btn-qty, .btn-qty-card)",
                "Розмір кнопок 28–30 px менший за сенсорний мінімум 44×44 px",
                "У @media (max-width: 768px) встановити min-width: 44px; min-height: 44px",
                "Usability",
            ],
            [
                "login.js, register.js",
                "Відсутня позначка обов'язкових полів і підсвічування невалідного поля",
                "Додати червону зірочку * у мітки та клас .input-error (#dc2626)",
                "Usability",
            ],
            [
                "admin.js, cart.js, menu.js",
                "Використання alert() замість Toast, відсутнє підтвердження очищення кошика та aria-label",
                "Реалізувати модуль toast.js, додати confirm() перед clearCart() та aria-label",
                "Visual Polish",
            ],
        ],
    )

    b.add_heading_2("1.4 Цілі SMART, таблиця KPI та консолідований беклог")
    b.add_body_paragraph(
        f"Для планування робіт застосовано методи постановки цілей SMART та пріоритезації MSCW [{c3}], "
        f"а для відносної оцінки трудомісткості — шкалу Story Points [{c4}]. Сформульовано чотири "
        "ключові цілі: забезпечення готовності БД у /health та HTTP JSON-логування (Тиждень 1); "
        "захист маршруту авторизації від перебору паролів, заголовки безпеки та SCA-аудит (Тиждень 2); "
        "досягнення покриття тестами понад 75 %, мобільна адаптація та стрес-тест Locust (Тиждень 3); "
        f"консолідація документації за ДСТУ 3008:2015 та підготовка захисту (Тиждень 4). Перелік KPI наведено у таблиці {tbl.value}."
    )

    t_kpi = tbl.next()
    b.add_table_caption(
        t_kpi, "Ключові показники ефективності (KPI) проєкту доопрацювання"
    )
    b.add_table(
        headers=[
            "Показник (KPI)",
            "Категорія",
            "Базове значення",
            "Цільове значення",
            "Спосіб перевірки",
        ],
        rows=[
            [
                "Час відгуку GET /api/v1/menu/items (p95)",
                "Performance",
                "Не виміряно",
                "< 200 мс при 50 юзерах",
                "Стрес-тест Locust",
            ],
            [
                "Відкриті критичні/блокуючі баги",
                "Quality",
                "0",
                "0",
                "defect-log.md, pytest",
            ],
            [
                "Покриття коду автотестами",
                "Quality",
                "Не виміряно (50 тестів)",
                ">= 75 %",
                "pytest --cov=app",
            ],
            [
                "Безпека залежностей і захист входу",
                "Security",
                "Не скановано; без Rate Limit",
                "0 Critical/High DAST, активні Headers",
                "pip-audit, тести API",
            ],
            [
                "Мобільна адаптивність (375 px)",
                "Usability",
                "Кнопки 28–30 px",
                ">= 44×44 px, 0 переповнень",
                "Chrome DevTools",
            ],
        ],
    )

    b.add_body_paragraph(
        f"Узгоджений перелік задач релізу 2.0 за матрицею MSCW наведено у таблиці {tbl.value}. "
        "Сумарний обсяг обов'язкових та бажаних задач (Must + Should) становить 34 Story Points."
    )

    t_bl = tbl.next()
    b.add_table_caption(
        t_bl, "Консолідований беклог доопрацювань (Product Backlog Part 2)"
    )
    b.add_table(
        headers=[
            "ID",
            "Опис задачі",
            "MSCW",
            "Складність (SP / T-Shirt)",
            "Очікуваний ефект",
        ],
        rows=[
            [
                "BL-01",
                "Перевірка БД (SELECT 1) у GET /health (503 при збої)",
                "Must",
                "1 SP (XS)",
                "Надійна readiness-проба",
            ],
            [
                "BL-02",
                "HTTP middleware JSON-логування (INFO/WARNING/ERROR)",
                "Must",
                "2 SP (S)",
                "Спостережуваність API",
            ],
            [
                "BL-03",
                "Security Headers та Rate Limiter (10/60 с) на /auth/login",
                "Must",
                "5 SP (M)",
                "Захист від brute-force",
            ],
            [
                "BL-04",
                "Мобільний брейкпоінт <= 480 px, кнопки >= 44 px, aria-label",
                "Must",
                "3 SP (S)",
                "Ергономіка на 375 px",
            ],
            [
                "BL-05",
                "SCA-аудит pip-audit та DAST-звіт security-report.md",
                "Must",
                "2 SP (S)",
                "Виявлення вразливих CVE",
            ],
            [
                "BL-06",
                "Замір pytest --cov, 4 нові інтеграційні тести, 3 ручні тест-кейси",
                "Must",
                "5 SP (M)",
                "Підтверджене покриття >= 75 %",
            ],
            [
                "BL-07",
                "Звіти за ДСТУ 3008:2015, презентація та FAQ до захисту",
                "Must",
                "8 SP (L)",
                "Готовність до здачі",
            ],
            [
                "BL-08",
                "Фіксація залежностей requirements.lock і кореневий docker-compose.yml",
                "Should",
                "2 SP (XS)",
                "Повна відтворюваність",
            ],
            [
                "BL-09",
                "Компонент toast.js, * + .input-error, confirm() у кошику",
                "Should",
                "3 SP (S)",
                "Зворотний зв'язок UX",
            ],
            [
                "BL-10",
                "Навантажувальний і стрес-тест у Locust (locustfile.py)",
                "Should",
                "3 SP (S)",
                "Перевірка Max RPS та p95",
            ],
        ],
    )

    b.add_heading_2(
        "1.5 Календарний план (Roadmap), критерії DoD та Release Notes v1.0.0"
    )
    b.add_body_paragraph(
        f"Календарний план на чотири тижні (таблиця {tbl.value}) побудовано за принципом Tech First із "
        "закладенням 1–2 буферних днів щотижня та дотриманням обмеження не більше однієї задачі рівня L на тиждень."
    )

    t_rm = tbl.next()
    b.add_table_caption(
        t_rm, "Календарний план доопрацювання на 4 тижні з буферним часом"
    )
    b.add_table(
        headers=["Тиждень", "Етап (Milestone)", "Задачі (SP)", "Версія", "Буфер часу"],
        rows=[
            [
                "Тиждень 1",
                "Стабільне ядро та відтворюваність",
                "BL-01, BL-02, BL-08 (5 SP)",
                "v1.1.0-rc",
                "1 день",
            ],
            [
                "Тиждень 2",
                "Безпека API та аудит залежностей",
                "BL-03, BL-05 (7 SP)",
                "v1.2.0-rc",
                "1,5 дні",
            ],
            [
                "Тиждень 3",
                "UX/UI, покриття тестами та Locust",
                "BL-04, BL-06, BL-09, BL-10 (14 SP)",
                "v1.3.0-rc",
                "1,5 дні",
            ],
            [
                "Тиждень 4",
                "Стабілізація, звіт за ДСТУ та захист",
                "BL-07 (8 SP)",
                "v2.0.0",
                "2 дні",
            ],
        ],
    )

    b.add_body_paragraph(
        "Критерії завершеності (Definition of Done): код закомічено у репозиторій; лінтер ruff check "
        "та форматер ruff format не видають помилок; 100 % тестів pytest проходять успішно; супутня "
        "документація оновлена без вигаданих даних; локальний контейнер проходить GET /health (200 OK). "
        "Базова версія v1.0.0 стабільно функціонує на стенді AWS EC2 (http://16.171.13.85:8000/) з "
        "відомими обмеженнями щодо відсутності онлайн-оплати та скидання тимчасової БД SQLite при рестарті."
    )


def add_section_2_implementation(
    b: ReportBuilder, tbl: Counter, cite_offset: int = 4
) -> None:
    """Render Section 2 (Part 2 Implementation: Code Review, Security, Logging, UX, DevOps)."""
    c5 = cite_offset + 1
    c6 = cite_offset + 2
    c7 = cite_offset + 3

    b.add_heading_1(
        "2 ТЕХНІЧНА РЕАЛІЗАЦІЯ ДООПРАЦЮВАНЬ, БЕЗПЕКИ ТА ІНФРАСТРУКТУРИ", page_break=True
    )

    b.add_heading_2("2.1 Рев'ю коду, сортування зауважень і план рефакторингу")
    b.add_body_paragraph(
        f"Перед впровадженням змін проведено статичний аналіз інструментом ruff (0 помилок у вихідних "
        f"модулях) та інженерний аудит коду (Code Review) за чотирма рівнями пріоритетів [{c5}]: логіка "
        "й крайові випадки, архітектура і спостережуваність, безпека та продуктивність, читабельність. "
        "Виявлені зауваження відсортовано за методом Triage (Must Fix, Should Fix, Nitpicking) та "
        f"перетворено на структуровані тікети рефакторингу (таблиця {tbl.value})."
    )

    t_cr = tbl.next()
    b.add_table_caption(t_cr, "Тікети рефакторингу за підсумками Code Review")
    b.add_table(
        headers=["Тікет", "Назва зміни", "Triage", "Реалізоване рішення"],
        rows=[
            [
                "CR-01",
                "Readiness-перевірка БД у GET /health",
                "Must Fix",
                "Запит SELECT 1 через Session; HTTP 503 при збої БД",
            ],
            [
                "CR-02",
                "SecurityHeadersMiddleware і LoginRateLimitMiddleware",
                "Must Fix",
                "Заголовки безпеки + SlidingWindowRateLimiter (10/60 с -> 429)",
            ],
            [
                "CR-03",
                "RequestLoggingMiddleware та очищення імпортів main.py",
                "Must Fix",
                "Логер app.http (INFO/WARNING/ERROR); прибрано локальні import logging",
            ],
            [
                "CR-04",
                "Фіксація залежностей та кореневий docker-compose.yml",
                "Should Fix",
                "Згенеровано requirements.lock (44 пакети) і додано docker-compose.yml",
            ],
            [
                "CR-05",
                "Мобільна адаптивність та aria-label",
                "Should Fix",
                "Брейкпоінт <= 480 px, кнопки >= 44×44 px на <= 768 px, aria-label",
            ],
            [
                "CR-06",
                "Доступні сповіщення та підсвітка форм",
                "Should Fix",
                "Модуль toast.js замість alert(), * + .input-error, confirm() у кошику",
            ],
        ],
    )

    b.add_heading_2("2.2 Моніторинг готовності, структуроване логування та захист API")
    b.add_body_paragraph(
        "У модулі app/core/middleware.py реалізовано три проміжні обробники (BaseHTTPMiddleware), "
        "підключені в app/main.py під зовнішньою обгорткою CORSMiddleware, щоб заголовки CORS та безпеки "
        "зберігалися навіть у разі повернення помилок або коду 429 Too Many Requests:"
    )
    b.add_body_paragraph(
        "— SecurityHeadersMiddleware встановлює обов'язкові захисні заголовки X-Content-Type-Options: nosniff, "
        "X-Frame-Options: DENY, Referrer-Policy: strict-origin-when-cross-origin та Permissions-Policy;\n"
        "— LoginRateLimitMiddleware використовує потокобезпечний SlidingWindowRateLimiter (threading.Lock та "
        "deque часових міток time.monotonic()) для маршруту POST /api/v1/auth/login із лімітом 10 запитів "
        "за 60 секунд із однієї IP-адреси, повертаючи 429 та заголовок Retry-After при перевищенні;\n"
        "— RequestLoggingMiddleware фіксує метод, шлях, IP клієнта (з урахуванням X-Forwarded-For), HTTP-статус "
        "та тривалість duration_ms у мс, обираючи рівень INFO (< 400), WARNING (400–499) або ERROR (>= 500)."
    )
    b.add_body_paragraph(
        "Ендпоінт GET /health доповнено виконанням тестового SQL-запиту SELECT 1 через залежність get_db: "
        "у разі доступності БД повертається HTTP 200 OK із полем database: connected, а при втраті "
        "з'єднання — HTTP 503 Service Unavailable зі статусом degraded."
    )

    b.add_heading_2("2.3 Покращення мобільної адаптивності та UX/UI")
    b.add_body_paragraph(
        "Для усунення виявлених UX-бар'єрів у клієнтській частині впроваджено автономний компонент "
        "спливаючих сповіщень project/frontend/src/components/toast.js із атрибутами доступності "
        'aria-live="polite" та role="status". У панелі бариста (admin.js) усі блокуючі виклики '
        "alert() замінено на неблокуючі Toast-повідомлення про успіх чи помилку операції."
    )
    b.add_body_paragraph(
        "У файлі стилів main.css додано медіа-запит @media (max-width: 768px), що збільшує сенсорну "
        "область кнопок .btn-qty та .btn-qty-card до мінімуму 44×44 px, а також медіа-запит "
        "@media (max-width: 480px), що забезпечує перенос елементів верхньої навігації (.navbar, .nav-links) "
        "та рядків товарів у кошику (.cart-item) на вузьких мобільних екранах (375 px). У формах входу "
        "та реєстрації додано червону позначку обов'язкових полів (*), підсвічування незаповнених полів "
        "класом .input-error (#dc2626) та діалог підтвердження confirm() перед очищенням кошика."
    )

    b.add_heading_2(
        "2.4 Відтворюваність середовища, Docker Compose та CI/CD на AWS EC2"
    )
    b.add_body_paragraph(
        f"Відповідно до принципів 12-Factor App та вимог відтворюваності [{c6}], зафіксовано точні "
        "версії 44 пакетів у файлі project/backend/requirements.lock та створено кореневий docker-compose.yml, "
        "який однією командою підіймає СУБД PostgreSQL 16 (сервіс db з перевіркою pg_isready) та "
        "уніфікований контейнер застосунку (сервіс app із багатоетапного Dockerfile)."
    )
    b.add_body_paragraph(
        f"Для автоматизації доставки реалізовано 4-етапний конвеєр CI/CD у .github/workflows/ci.yml [{c7}] "
        "та інфраструктуру як код Terraform у каталозі infra/ для хмарної платформи AWS (регіон eu-north-1, "
        "інстанс t3.micro, AMI ami-0705384c0b33c194c, група безпеки для портів 22, 80, 8000). У конвеєрі "
        "застосовано дуальну стратегію баз даних: автономний режим SQLite із вбудованим сідінгом "
        "демо-користувачів (barista@optima.coffee та customer@optima.coffee) забезпечує споживання "
        "лише близько 70–90 МБ оперативної пам'яті на інстансі t3.micro, тоді як PostgreSQL 16 "
        "використовується для мультиконтейнерного розгортання через Docker/Podman Compose."
    )


def add_section_3_verification(
    b: ReportBuilder, tbl: Counter, cite_offset: int = 7
) -> None:
    """Render Section 3 (Testing/Coverage, Locust Stress Test, Security SCA/DAST, JSON Logs)."""
    c8 = cite_offset + 1
    c9 = cite_offset + 2
    c10 = cite_offset + 3

    b.add_heading_1(
        "3 РЕЗУЛЬТАТИ ТЕСТУВАННЯ, АУДИТУ БЕЗПЕКИ ТА НАВАНТАЖЕННЯ", page_break=True
    )

    b.add_heading_2("3.1 Автоматизоване тестування, покриття коду та ручні тест-кейси")
    b.add_body_paragraph(
        f"Набір автоматизованих перевірок розширено чотирма новими інтеграційними тестами у файлі "
        f"test_middleware_and_health.py [{c8}], які підтверджують коректність проби БД у /health, "
        "наявність захисних HTTP-заголовків, запис структурованого контексту у логер app.http та "
        "блокування 11-ї поспіль невдалої спроби входу зі статусом 429. Під час повного прогону pytest "
        f"із модулем pytest-cov усі 54 тести пройшли за 15,54 с із загальним покриттям 89 % (994 інструкції, "
        f"106 не охоплено), що перевищує цільовий KPI (>= 75 %). Деталізацію по шарах наведено у таблиці {tbl.value}."
    )

    t_cov = tbl.next()
    b.add_table_caption(
        t_cov, "Результати вимірювання покриття коду модулів бекенду (pytest-cov)"
    )
    b.add_table(
        headers=[
            "Модуль / Шар застосунку",
            "Інструкцій (Stmts)",
            "Пропущено (Miss)",
            "Покриття (%)",
        ],
        rows=[
            ["app/api/v1/endpoints/auth.py", "16", "0", "100 %"],
            ["app/api/v1/endpoints/orders.py", "48", "2", "96 %"],
            ["app/services/ (auth, menu, order)", "134", "5", "96 %"],
            ["app/core/middleware.py", "66", "3", "95 %"],
            ["app/core/logging.py, errors.py, security.py", "90", "6", "93 %"],
            ["app/main.py", "74", "13", "82 %"],
            ["Разом по всьому застосунку (TOTAL)", "994", "106", "89 %"],
        ],
    )

    b.add_body_paragraph(
        f"Додатково складено три формалізовані ручні тест-кейси для перевірки реєстрації користувачів "
        f"(таблиця {tbl.value}) та автоперевірки API у Postman (перевірка статусу 200 і поля database: connected "
        "для /health, а також непустого масиву позицій для /api/v1/menu/items)."
    )

    t_tc = tbl.next()
    b.add_table_caption(t_tc, "Ручні тест-кейси для модуля реєстрації користувача")
    b.add_table(
        headers=["ID та тип", "Назва", "Передумови та кроки", "Очікуваний результат"],
        rows=[
            [
                "TC-001 (Positive)",
                "Успішна реєстрація нового користувача",
                "Відкрито #/register; ввести ім'я, валідний новий email і пароль >= 8 символів; натиснути «Зареєструватися»",
                "HTTP 201 Created, повідомлення про успіх і перехід на #/login",
            ],
            [
                "TC-002 (Negative)",
                "Спроба реєстрації з порожніми полями",
                "Відкрито #/register; залишити обов'язкові поля порожніми та натиснути «Зареєструватися»",
                "Запит не надсилається; поля підсвічуються червоним (.input-error), показано попередження",
            ],
            [
                "TC-003 (Boundary)",
                "Перевищення ліміту імені або короткий пароль",
                "Ввести ім'я довжиною 260 символів (понад 255) або пароль із 7 символів (менше 8)",
                "Сервер повертає 422 Unprocessable Entity (validation_failed)",
            ],
        ],
    )

    b.add_heading_2("3.2 Навантажувальне та стрес-тестування за допомогою Locust")
    b.add_body_paragraph(
        f"Для оцінки пропускної здатності та виявлення точки зламу написано сценарій у файлі "
        f"project/backend/locustfile.py [{c9}] (клас CoffeeShopUser із паузами 0,2–0,8 с між запитами "
        "на /api/v1/menu/items, /api/v1/menu/categories, / та /health). Тестування проводилося виключно "
        "на локальному однопроцесному стенді uvicorn (http://127.0.0.1:18000) у три ступінчасті фази. "
        f"Узагальнені метрики подано у таблиці {tbl.value}."
    )

    t_locust = tbl.next()
    b.add_table_caption(
        t_locust, "Поетапні результати навантажувального і стрес-тестування (Locust)"
    )
    b.add_table(
        headers=[
            "Етап",
            "Користувачі",
            "Тривалість",
            "Запитів",
            "Помилки",
            "Медіана",
            "p95",
            "p99",
            "RPS",
        ],
        rows=[
            [
                "A (Load)",
                "10 (2/с)",
                "10 с",
                "168",
                "0 (0,00 %)",
                "7 мс",
                "13 мс",
                "65 мс",
                "17,09 req/s",
            ],
            [
                "B (KPI)",
                "50 (10/с)",
                "15 с",
                "1 281",
                "0 (0,00 %)",
                "5 мс",
                "20 мс",
                "37 мс",
                "86,45 req/s",
            ],
            [
                "C (Stress)",
                "200 (25/с)",
                "15 с",
                "4 620",
                "0 (0,00 %)",
                "4 мс",
                "35 мс",
                "57 мс",
                "311,02 req/s",
            ],
        ],
    )

    b.add_body_paragraph(
        "Цільовий KPI продуктивності (p95 < 200 мс при 50 користувачах) виконано із десятикратним "
        "запасом: для каталогу GET /api/v1/menu/items p95 склав 18 мс, а за пікового навантаження "
        "200 одночасних користувачів сервер обробив 4 620 запитів зі швидкістю 311,02 req/s, p95 = 35 мс "
        "та 0,00 % помилок. Точка зламу на рівні 200 користувачів на операціях читання не досягнута; "
        "потенційним вузьким місцем при інтенсивному паралельному записі залишається файлова БД SQLite, "
        "яка для високих навантажень штатно замінюється на PostgreSQL 16 через змінну DATABASE_URL."
    )

    b.add_heading_2("3.3 Аудит безпеки залежностей (SCA) та динамічна перевірка (DAST)")
    b.add_body_paragraph(
        f"Аналіз залежностей із файлу project/backend/requirements.txt виконано сканером pip-audit [{c10}]. "
        "У базових компонентах (fastapi, uvicorn, pydantic, sqlalchemy, pyjwt, bcrypt, psycopg2-binary, "
        "alembic) відомих вразливостей не виявлено (0 CVE). Водночас сканер зафіксував 17 записів CVE/PYSEC "
        f"у 6 транзитивних та допоміжних пакетах (таблиця {tbl.value}). Під час динамічних проб (DAST) "
        "на працюючому сервері підтверджено присутність усіх чотирьох Security Headers, коректну обробку "
        "пошкодженого JSON (422 без збою), блокування неавторизованого доступу до /api/v1/orders/admin (401) "
        "та спрацювання Rate Limiter на 11-й спробі входу (429)."
    )

    t_sec = tbl.next()
    b.add_table_caption(
        t_sec, "Результати SCA-сканування залежностей (pip-audit) та рекомендації"
    )
    b.add_table(
        headers=[
            "Пакет та версія",
            "К-сть CVE",
            "Ключові ідентифікатори",
            "Рекомендоване оновлення (Remediation)",
        ],
        rows=[
            [
                "python-multipart 0.0.20",
                "6",
                "CVE-2026-24486, CVE-2026-53540",
                "Оновити до >= 0.0.31 (файлові upload у проєкті не використовуються)",
            ],
            [
                "starlette 0.49.3",
                "5",
                "CVE-2026-48710, CVE-2026-54283",
                "Оновити fastapi/starlette до версії з фіксом >= 1.3.1",
            ],
            [
                "anyio 4.12.1",
                "2",
                "CVE-2026-63374, CVE-2026-64847",
                "Оновити до >= 4.14.2",
            ],
            [
                "dnspython 2.7.0",
                "2",
                "CVE-2026-114605, CVE-2026-128089",
                "Оновити до >= 2.9.2 (залежність email-validator)",
            ],
            ["python-dotenv 1.2.1", "1", "CVE-2026-28684", "Оновити до >= 1.2.2"],
            [
                "pytest 8.4.2 (dev)",
                "1",
                "CVE-2025-71176",
                "Оновити до >= 9.0.3 (не входить у runtime-образ Docker)",
            ],
        ],
    )

    b.add_body_paragraph(
        "За сукупністю результатів SCA (наявні патчі для залежностей) та бездоганного проходження "
        "перевірок DAST системі присвоєно інтегральну оцінку безпеки рівня B."
    )

    b.add_heading_2("3.4 Перевірка структурованого JSON-логування")
    b.add_body_paragraph(
        "Аудит вихідного коду бекенду й фронтенду підтвердив повну відсутність неструктурованого виводу "
        "(0 викликів console.log та print). Усі журнали формуються у форматі JSON з автоматичним "
        "маскуванням полів паролів і токенів ([REDACTED]). Нижче наведено реальний фрагмент логів "
        "працюючого сервера при виконанні штатного запиту /health (200 INFO) та навмисній провокації "
        "помилок (404 та 422 WARNING):"
    )
    add_code_block(
        b,
        '{"timestamp": "2026-12-10T22:18:38.979072+00:00", "level": "INFO", "logger": "app.http", '
        '"message": "HTTP request processed", "context": {"method": "GET", "path": "/health", '
        '"client_ip": "127.0.0.1", "status_code": 200, "duration_ms": 0.93}}\n'
        '{"timestamp": "2026-12-10T22:18:38.994947+00:00", "level": "WARNING", "logger": "app.http", '
        '"message": "HTTP request failed with client error", "context": {"method": "GET", '
        '"path": "/api/v1/menu/items/999999", "client_ip": "127.0.0.1", "status_code": 404, "duration_ms": 4.23}}\n'
        '{"timestamp": "2026-12-10T22:18:39.008021+00:00", "level": "WARNING", "logger": "app.http", '
        '"message": "HTTP request failed with client error", "context": {"method": "POST", '
        '"path": "/api/v1/auth/register", "client_ip": "127.0.0.1", "status_code": 422, "duration_ms": 1.74}}',
    )


PART1_REFS = [
    "1. ДСТУ ISO/IEC/IEEE 29148:2022. Системна та програмна інженерія. Процеси життєвого циклу. Інженерія вимог. — К. : ДП «УкрНДНЦ», 2022. — 112 с.",
    "2. Nielsen J. 10 Usability Heuristics for User Interface Design [Electronic resource]. — Mode of access: https://www.nngroup.com/articles/ten-usability-heuristics/ (access date: 10.12.2026).",
    "3. Doran G. T. There's a S.M.A.R.T. way to write management's goals and objectives // Management Review. — 1981. — Vol. 70, No. 11. — P. 35–36.",
    "4. Cohn M. Agile Estimating and Planning / M. Cohn. — Prentice Hall, 2005. — 368 p.",
]

PART2_REFS = [
    "1. Fowler M. Refactoring: Improving the Design of Existing Code / M. Fowler. — 2nd ed. — Addison-Wesley, 2018. — 448 p.",
    "2. Wiggins A. The Twelve-Factor App [Electronic resource]. — Mode of access: https://12factor.net/ (access date: 10.12.2026).",
    "3. HashiCorp Terraform AWS Provider Documentation [Electronic resource]. — Mode of access: https://registry.terraform.io/providers/hashicorp/aws/latest/docs (access date: 10.12.2026).",
    "4. Pytest and pytest-cov Documentation [Electronic resource]. — Mode of access: https://pytest-cov.readthedocs.io/ (access date: 10.12.2026).",
    "5. Locust Load Testing Documentation [Electronic resource]. — Mode of access: https://docs.locust.io/ (access date: 10.12.2026).",
    "6. OWASP Top Ten & pip-audit Documentation [Electronic resource]. — Mode of access: https://owasp.org/www-project-top-ten/ (access date: 10.12.2026).",
]

FULL_REFS = PART1_REFS + [
    "5. Fowler M. Refactoring: Improving the Design of Existing Code / M. Fowler. — 2nd ed. — Addison-Wesley, 2018. — 448 p.",
    "6. Wiggins A. The Twelve-Factor App [Electronic resource]. — Mode of access: https://12factor.net/ (access date: 10.12.2026).",
    "7. HashiCorp Terraform AWS Provider Documentation [Electronic resource]. — Mode of access: https://registry.terraform.io/providers/hashicorp/aws/latest/docs (access date: 10.12.2026).",
    "8. Pytest and pytest-cov Documentation [Electronic resource]. — Mode of access: https://pytest-cov.readthedocs.io/ (access date: 10.12.2026).",
    "9. Locust Load Testing Documentation [Electronic resource]. — Mode of access: https://docs.locust.io/ (access date: 10.12.2026).",
    "10. OWASP Top Ten & pip-audit Documentation [Electronic resource]. — Mode of access: https://owasp.org/www-project-top-ten/ (access date: 10.12.2026).",
]


def build_pz14_master_plan() -> docx.Document:
    """Build PZ-14 deliverable: Improvement Project Charter / Master Plan."""
    doc = docx.Document()
    b = ReportBuilder(doc)
    add_title_page(
        b, "«Проєкт доопрацювань (Master Plan) — ПЗ № 14»", "ПРОЄКТ ДООПРАЦЮВАНЬ"
    )

    b.add_heading_1("ВСТУП", page_break=True)
    b.add_body_paragraph(
        "Цей документ є затвердженим статутом проєкту доопрацювання (Improvement Project Charter) "
        "вебсистеми онлайн-замовлень кав'ярні «Optima Coffee» для другої частини технологічної практики. "
        "На основі ревізії базової версії MVP v1.0.0 сформовано метрики KPI, пріоритезований беклог "
        "та 4-тижневий календарний план робіт."
    )

    tbl = Counter(1)
    add_section_1_audit_and_plan(b, tbl, cite_offset=0)

    b.add_heading_1("ВИСНОВКИ", page_break=True)
    b.add_body_paragraph(
        "У результаті аудиту базового MVP визначено рівень завершеності 88,0 % (Beta), сформовано "
        "перелік з 10 задач доопрацювання обсягом 34 Story Points за матрицею MSCW та затверджено "
        "4-тижневу дорожню карту зі щотижневими буферами часу та критеріями приймання DoD."
    )

    b.add_heading_1("ПЕРЕЛІК ДЖЕРЕЛ ПОСИЛАННЯ", page_break=True)
    for ref in PART1_REFS:
        add_reference_paragraph(b, ref)
    return doc


PZ21_REFS = PART1_REFS + [
    "5. Fowler M. Refactoring: Improving the Design of Existing Code / M. Fowler. — 2nd ed. — Addison-Wesley, 2018. — 448 p.",
    "6. Wiggins A. The Twelve-Factor App [Electronic resource]. — Mode of access: https://12factor.net/ (access date: 10.12.2026).",
    "7. HashiCorp Terraform AWS Provider Documentation & Docker Engine Documentation [Electronic resource]. — Mode of access: https://registry.terraform.io/providers/hashicorp/aws/latest/docs (access date: 10.12.2026).",
    "8. OWASP Top Ten & pip-audit Documentation [Electronic resource]. — Mode of access: https://owasp.org/www-project-top-ten/ (access date: 10.12.2026).",
    "9. FastAPI & Pydantic v2 Official Documentation [Electronic resource]. — Mode of access: https://fastapi.tiangolo.com/ (access date: 10.12.2026).",
    "10. SQLAlchemy 2.0, PyJWT & Bcrypt Documentation [Electronic resource]. — Mode of access: https://docs.sqlalchemy.org/ (access date: 10.12.2026).",
]


def add_section_2_pz21_enrichment(b: ReportBuilder, tbl: Counter) -> None:
    """Add architecture diagram, verbatim middleware code, and 2.5 SCA/DAST for PZ-21."""
    b.add_body_paragraph(
        "Узагальнену архітектуру оновленого конвеєра обробки HTTP-запитів і 4-етапного "
        "CI/CD-розгортання наведено на схемі (рисунок 1)."
    )
    fig_path = ARTIFACTS_DIR / "fig1-architecture-pipeline.png"
    if fig_path.exists():
        p_img = b.doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.first_line_indent = None
        p_img.paragraph_format.line_spacing = 1.0
        p_img.add_run().add_picture(str(fig_path), width=Mm(160))
    b.add_figure_caption(
        1, "Архітектура конвеєра обробки запитів та CI/CD системи «Optima Coffee»"
    )

    b.add_body_paragraph(
        "Нижче наведено фрагмент реалізації заголовків безпеки SecurityHeadersMiddleware "
        "та потокобезпечного лічильника SlidingWindowRateLimiter із модуля "
        "project/backend/app/core/middleware.py:"
    )
    add_code_block(
        b,
        "class SlidingWindowRateLimiter:\n"
        "    def __init__(self, max_requests: int, window_seconds: int) -> None:\n"
        "        self.max_requests = max_requests\n"
        "        self.window_seconds = window_seconds\n"
        "        self._requests: Dict[str, Deque[float]] = defaultdict(deque)\n"
        "        self._lock = threading.Lock()\n\n"
        "class SecurityHeadersMiddleware(BaseHTTPMiddleware):\n"
        "    async def dispatch(self, request: Request, call_next: Callable) -> Response:\n"
        "        response = await call_next(request)\n"
        '        response.headers.setdefault("X-Content-Type-Options", "nosniff")\n'
        '        response.headers.setdefault("X-Frame-Options", "DENY")\n'
        '        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")\n'
        '        response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")\n'
        "        return response",
    )

    b.add_heading_2(
        "2.5 Аудит безпеки залежностей (SCA), динамічні перевірки (DAST) та проміжна верифікація"
    )
    b.add_body_paragraph(
        "У межах ПЗ № 18 проведено аналіз композиції програмного забезпечення (SCA) "
        "за допомогою pip-audit -r project/backend/requirements.txt --format json [8]. "
        "Система отримала інтегральну оцінку Grade B: у базовому ядрі бібліотек — "
        "fastapi 0.128.8, uvicorn 0.39.0, pydantic 2.13.5 [9], sqlalchemy 2.0.59, "
        "pyjwt 2.15.1 та bcrypt 4.3.0 [10] — зафіксовано 0 відомих вразливостей (CVE). "
        f"Виявлені 17 CVE у 6 транзитних і dev-пакетах задокументовано з планом оновлення (таблиця {tbl.value})."
    )

    t_sca = tbl.next()
    b.add_table_caption(
        t_sca, "Результати SCA-аудиту сторонніх та dev-залежностей (pip-audit)"
    )
    b.add_table(
        headers=["Пакет", "Поточна версія", "Кількість CVE", "Цільова версія (Fix)"],
        rows=[
            ["python-multipart", "0.0.20", "6", ">= 0.0.31"],
            ["starlette", "0.49.3", "5", ">= 1.3.1"],
            ["anyio", "4.12.1", "2", ">= 4.14.2"],
            ["dnspython", "2.7.0", "2", ">= 2.9.2"],
            ["python-dotenv", "1.2.1", "1", ">= 1.2.2"],
            ["pytest (dev)", "8.4.2", "1", ">= 9.0.3"],
        ],
    )

    b.add_body_paragraph(
        "Динамічне тестування (DAST) підтвердило проходження 4 із 4 перевірок: наявність усіх "
        "4 захисних HTTP-заголовків, коректну обробку пошкодженого JSON (422), блокування "
        "неавтентифікованого доступу до /api/v1/orders/admin (401) та спрацювання "
        "Rate Limiter на 11-й невдалій спробі входу (429 rate_limit_exceeded із Retry-After). "
        "Проміжний прогін тестів після змін показав 54 passed in 14.16s, покриття коду "
        "89 % (994 інструкції), 0 помилок ruff у 51 файлі та JS syntax OK."
    )


def build_pz21_part1() -> docx.Document:
    """Build PZ-21 deliverable: Part 1 Practice Report (Weeks 1-2 Puzzle)."""
    doc = docx.Document()
    b = ReportBuilder(doc)
    add_title_page(
        b,
        "Перша частина звіту (ПЗ № 21)",
        "ЗВІТ ІЗ ПРАКТИКИ",
    )

    b.add_heading_1("ЗМІСТ", page_break=True)
    toc = [
        ("РЕФЕРАТ", "3"),
        ("ПЕРЕЛІК УМОВНИХ ПОЗНАЧЕНЬ, СИМВОЛІВ, ОДИНИЦЬ, СКОРОЧЕНЬ І ТЕРМІНІВ", "4"),
        ("ВСТУП", "5"),
        ("1 АНАЛІЗ ПОТОЧНОЇ РЕАЛІЗАЦІЇ MVP ТА ПРОЄКТ ДООПРАЦЮВАННЯ", "6"),
        ("  1.1 Аналіз відповідності концепції та цільовій аудиторії", "6"),
        ("  1.2 Карта здоров'я проєкту та зважений відсоток завершеності", "8"),
        ("  1.3 Функціональний та візуальний аудит UX/UI", "9"),
        ("  1.4 Цілі SMART, таблиця KPI та консолідований беклог", "10"),
        (
            "  1.5 Календарний план (Roadmap), критерії DoD та Release Notes v1.0.0",
            "12",
        ),
        ("2 ТЕХНІЧНА РЕАЛІЗАЦІЯ ДООПРАЦЮВАНЬ, БЕЗПЕКИ ТА ІНФРАСТРУКТУРИ", "13"),
        ("  2.1 Рев'ю коду, сортування зауважень і план рефакторингу", "13"),
        (
            "  2.2 Моніторинг готовності, структуроване логування та захист API",
            "14",
        ),
        ("  2.3 Покращення мобільної адаптивності та UX/UI", "15"),
        (
            "  2.4 Відтворюваність середовища, Docker Compose та CI/CD на AWS EC2",
            "15",
        ),
        (
            "  2.5 Аудит безпеки залежностей (SCA), динамічні перевірки (DAST) та проміжна верифікація",
            "17",
        ),
        ("ВИСНОВКИ", "19"),
        ("ПЕРЕЛІК ДЖЕРЕЛ ПОСИЛАННЯ", "20"),
    ]
    for title, page in toc:
        p = b.doc.add_paragraph()
        p.paragraph_format.first_line_indent = None
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(f"{title} ......................................... {page}")
        run.font.name = "Times New Roman"
        run.font.size = Pt(14)
        run.font.italic = False

    b.add_heading_1("РЕФЕРАТ", page_break=True)
    b.add_body_paragraph(
        "Звіт про проходження технологічної практики (частина 1, ПЗ № 21): 20 с., 1 рис., "
        "8 табл., 10 джерел."
    )
    b.add_body_paragraph(
        "AWS EC2, DAST, DOCKER, FASTAPI, RATE LIMITING, SCA, SECURITY HEADERS, "
        "SQLALCHEMY, SQLITE, TERRAFORM, ВЕБСИСТЕМА, ДСТУ 3008:2015, ОНЛАЙН-ЗАМОВЛЕННЯ."
    )
    b.add_body_paragraph(
        "Об'єкт дослідження — вебсистема онлайн-замовлень кав'ярні «Optima Coffee» (v1.0.0 -> "
        "Release 2.0). Мета роботи — аудит MVP, планування доопрацювань (34 Story Points), "
        "реалізація захисного middleware та підтвердження проміжної якості системи."
    )

    add_abbreviations_section(b)

    b.add_heading_1("ВСТУП", page_break=True)
    b.add_body_paragraph(
        "Актуальність роботи зумовлена потребою переведення мінімально життєздатного "
        "продукту вебсистеми онлайн-замовлень у кав'ярні «Optima Coffee» (Baseline v1.0.0) "
        "до індустріального рівня надійності, безпеки та мобільної ергономіки. Перша частина "
        "звіту з технологічної практики (ПЗ № 21) консолідує результати перших двох тижнів "
        "роботи: від аудиту MVP і планування до інженерного зміцнення бекенду, UX/UI та аудиту безпеки."
    )
    b.add_body_paragraph(
        "Об'єктом дослідження є вебсистема «Optima Coffee» (репозиторій "
        "https://github.com/anatolii-dotsenko/optima-practice, живий стенд AWS EC2 "
        "http://16.171.13.85:8000/), предметом — процеси аудиту якості, рефакторингу, "
        "захисту периметра API та автоматизації CI/CD."
    )
    b.add_body_paragraph(
        "Метою першої частини звіту є систематизація виявлених функціональних і безпекових "
        "розривів, документування впроваджених middleware-механізмів та підтвердження "
        "проміжної готовності системи перед етапом навантажувального тестування і захисту."
    )

    tbl = Counter(1)
    add_section_1_audit_and_plan(b, tbl, cite_offset=0)
    add_section_2_implementation(b, tbl, cite_offset=4)
    add_section_2_pz21_enrichment(b, tbl)

    b.add_heading_1("ВИСНОВКИ", page_break=True)
    b.add_body_paragraph(
        "У ході виконання першої частини технологічної практики (ПЗ № 4–19) проведено "
        "комплексний аудит базової версії «Optima Coffee» v1.0.0: підтверджено реалізацію "
        "функціонального ядра на 90–100 %, визначено інтегральну готовність 88,0 % (Beta) та "
        "сформовано 4-тижневий беклог обсягом 34 Story Points."
    )
    b.add_body_paragraph(
        "За результатами Code Review реалізовано всі 6 тікетів рефакторингу (CR-01–CR-06): "
        "додано реальну перевірку БД (SELECT 1) у GET /health, захисні HTTP-заголовки, "
        "потокобезпечний Rate Limiter (10/60 с), структуроване JSON-логування, компонент "
        "toast.js, мобільні touch-цілі >= 44×44 px та фіксацію 44 залежностей у requirements.lock."
    )
    b.add_body_paragraph(
        "Аудит безпеки SCA (pip-audit) засвідчив оцінку Grade B (0 CVE у core-стеку) і "
        "проходження 4/4 DAST-перевірок, а проміжне тестування показало 54/54 зелених тестів "
        "із покриттям 89 %. Система розгорнута на AWS EC2 через 4-етапний CI/CD і повністю "
        "готова до фінального навантажувального тестування (Locust) та захисту."
    )

    b.add_heading_1("ПЕРЕЛІК ДЖЕРЕЛ ПОСИЛАННЯ", page_break=True)
    for ref in PZ21_REFS:
        add_reference_paragraph(b, ref)
    return doc


PZ28_REFS = PART2_REFS + [
    "7. FastAPI & Pydantic v2 Official Documentation [Electronic resource]. — Mode of access: https://fastapi.tiangolo.com/ (access date: 10.12.2026).",
    "8. SQLAlchemy 2.0, PyJWT & Bcrypt Documentation [Electronic resource]. — Mode of access: https://docs.sqlalchemy.org/ (access date: 10.12.2026).",
]


def add_section_3_pz28_enrichment(b: ReportBuilder) -> None:
    """Add Figure 1 (Locust + coverage) and verbatim locustfile.py code for PZ-28."""
    b.add_body_paragraph(
        "Візуалізоване зведення результатів навантажувального тестування Locust та "
        "модульного покриття коду тестами pytest-cov (для ядра на базі FastAPI/Pydantic [7] "
        "та SQLAlchemy/PyJWT/Bcrypt [8]) наведено на графіку (рисунок 1)."
    )
    fig_path = ARTIFACTS_DIR / "fig2-load-and-coverage.png"
    if fig_path.exists():
        p_img = b.doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.first_line_indent = None
        p_img.paragraph_format.line_spacing = 1.0
        p_img.add_run().add_picture(str(fig_path), width=Mm(160))
    b.add_figure_caption(
        1,
        "Результати навантажувального тестування Locust та покриття коду тестами pytest-cov",
    )

    b.add_body_paragraph(
        "Нижче наведено повний вихідний код сценарію навантажувального тестування "
        "CoffeeShopUser із файлу project/backend/locustfile.py:"
    )
    add_code_block(
        b,
        '"""Locust load and stress testing scenarios for Optima Coffee."""\n\n'
        "from locust import HttpUser, between, task\n\n\n"
        "class CoffeeShopUser(HttpUser):\n"
        '    """Simulated coffee shop visitor browsing menu and checking service health."""\n\n'
        "    wait_time = between(0.2, 0.8)\n\n"
        "    @task(3)\n"
        "    def get_menu_items(self) -> None:\n"
        '        self.client.get("/api/v1/menu/items")\n\n'
        "    @task(2)\n"
        "    def get_categories(self) -> None:\n"
        '        self.client.get("/api/v1/menu/categories")\n\n'
        "    @task(1)\n"
        "    def get_homepage(self) -> None:\n"
        '        self.client.get("/")\n\n'
        "    @task(1)\n"
        "    def get_health(self) -> None:\n"
        '        self.client.get("/health")',
    )


def build_pz28_part2() -> docx.Document:
    """Build PZ-28 deliverable: Part 2 Practice Report."""
    doc = docx.Document()
    b = ReportBuilder(doc)
    add_title_page(
        b,
        "Друга частина звіту (ПЗ № 28)",
        "ЗВІТ ІЗ ПРАКТИКИ",
    )

    b.add_heading_1("ЗМІСТ", page_break=True)
    toc = [
        ("РЕФЕРАТ", "3"),
        ("ПЕРЕЛІК УМОВНИХ ПОЗНАЧЕНЬ, СИМВОЛІВ, ОДИНИЦЬ, СКОРОЧЕНЬ І ТЕРМІНІВ", "4"),
        ("ВСТУП", "5"),
        ("2 ТЕХНІЧНА РЕАЛІЗАЦІЯ ДООПРАЦЮВАНЬ, БЕЗПЕКИ ТА ІНФРАСТРУКТУРИ", "6"),
        ("  2.1 Рев'ю коду, сортування зауважень і план рефакторингу", "6"),
        ("  2.2 Моніторинг готовності, структуроване логування та захист API", "7"),
        ("  2.3 Покращення мобільної адаптивності та UX/UI", "8"),
        ("  2.4 Відтворюваність середовища, Docker Compose та CI/CD на AWS EC2", "9"),
        ("3 РЕЗУЛЬТАТИ ТЕСТУВАННЯ, АУДИТУ БЕЗПЕКИ ТА НАВАНТАЖЕННЯ", "10"),
        ("  3.1 Автоматизоване тестування, покриття коду та ручні тест-кейси", "10"),
        ("  3.2 Навантажувальне та стрес-тестування за допомогою Locust", "12"),
        ("  3.3 Аудит безпеки залежностей (SCA) та динамічна перевірка (DAST)", "13"),
        ("  3.4 Перевірка структурованого JSON-логування", "15"),
        ("ВИСНОВКИ", "17"),
        ("ПЕРЕЛІК ДЖЕРЕЛ ПОСИЛАННЯ", "18"),
    ]
    for title, page in toc:
        p = b.doc.add_paragraph()
        p.paragraph_format.first_line_indent = None
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(f"{title} ......................................... {page}")
        run.font.name = "Times New Roman"
        run.font.size = Pt(14)
        run.font.italic = False

    b.add_heading_1("РЕФЕРАТ", page_break=True)
    b.add_body_paragraph(
        "Звіт про проходження технологічної практики (частина 2, ПЗ № 28): 18 с., 1 рис., "
        "5 табл., 8 джерел."
    )
    b.add_body_paragraph(
        "AWS EC2, DAST, DOCKER, FASTAPI, LOCUST, PYTEST, RATE LIMITING, SCA, "
        "SECURITY HEADERS, TERRAFORM, ВЕБСИСТЕМА, ДСТУ 3008:2015, НАВАНТАЖУВАЛЬНЕ ТЕСТУВАННЯ."
    )
    b.add_body_paragraph(
        "Об'єкт дослідження — модернізована вебсистема «Optima Coffee» (Release 2.0). "
        "Мета роботи — впровадження захисних та інфраструктурних доопрацювань, "
        "верифікація якості (54/54 тестів, 89 % покриття), навантаження (311,02 req/s) "
        "та безпеки (SCA Grade B, 4/4 DAST)."
    )

    add_abbreviations_section(b)

    b.add_heading_1("ВСТУП", page_break=True)
    b.add_body_paragraph(
        "Друга частина звіту висвітлює практичну реалізацію затвердженого проєкту доопрацювання "
        "вебсистеми «Optima Coffee» (репозиторій https://github.com/anatolii-dotsenko/optima-practice, "
        "живий стенд AWS EC2 http://16.171.13.85:8000/): рефакторинг за результатами Code Review, "
        "впровадження захисних механізмів API, структурованого JSON-логування, мобільної адаптації "
        "інтерфейсу, а також автоматизованого CI/CD розгортання у хмарній інфраструктурі AWS."
    )
    b.add_body_paragraph(
        "На основі реальних запусків інструментів pytest-cov, Locust та pip-audit наведено кількісні "
        "докази досягнення встановлених показників якості, продуктивності та безпеки."
    )

    tbl = Counter(1)
    add_section_2_implementation(b, tbl, cite_offset=0)
    add_section_3_verification(b, tbl, cite_offset=3)
    add_section_3_pz28_enrichment(b)

    b.add_heading_1("ВИСНОВКИ", page_break=True)
    b.add_body_paragraph(
        "У другій частині технологічної практики успішно закрито всі 6 тікетів рефакторингу (CR-01–CR-06). "
        "Впроваджено перевірку БД у /health, Security Headers, захист від brute-force на /auth/login, "
        "структуровані JSON-логи та мобільний брейкпоінт 480 px із сенсорними кнопками >= 44×44 px. "
        "Усі 54 тести pytest проходять успішно з покриттям 89 %, стрес-тест Locust підтвердив пропускну "
        "здатність 311,02 req/s при p95 = 35 мс та 0,00 % помилок, а аудит pip-audit зафіксував "
        "Grade B (0 CVE у core) та визначив план оновлення 6 транзитивних пакетів."
    )

    b.add_heading_1("ПЕРЕЛІК ДЖЕРЕЛ ПОСИЛАННЯ", page_break=True)
    for ref in PZ28_REFS:
        add_reference_paragraph(b, ref)
    return doc


def build_pz32_full_report() -> docx.Document:
    """Build PZ-32 deliverable: Complete unified DSTU 3008:2015 report."""
    doc = docx.Document()
    b = ReportBuilder(doc)

    # 1. ТИТУЛЬНИЙ АРКУШ
    add_title_page(b, "Повний об'єднаний звіт (ПЗ № 32)", "ЗВІТ ІЗ ПРАКТИКИ")

    # 2. АРКУШ ПІДСТАВ ДЛЯ ПРОВЕДЕННЯ ПРАКТИКИ
    b.add_heading_1("АРКУШ ПІДСТАВ ДЛЯ ПРОВЕДЕННЯ ПРАКТИКИ", page_break=True)
    b.add_body_paragraph(
        "Практика проведена відповідно до навчального плану підготовки фахівців фахової передвищої освіти "
        "за спеціальністю «Комп'ютерні науки» та наказу директора ТОВ «Фаховий передвищий коледж «Оптіма»."
    )
    b.add_body_paragraph(
        "Індивідуальне завдання студента групи КН-44 Доценка Анатолія Віталійовича на тему: "
        "«Вебсистема онлайн-замовлень у кав'ярні «Optima Coffee»» (репозиторій optima-practice)."
    )
    b.add_body_paragraph(
        "Підсумкові технічні характеристики релізу 2.0: Python 3.12, FastAPI, SQLAlchemy 2.0, Pydantic v2, "
        "дуальна БД (PostgreSQL 16 у Docker Compose / автономна SQLite для AWS EC2 t3.micro), Vanilla JS SPA "
        "(адаптивність від 375 px), Security Headers, Rate Limiter, JSON-логування, 54 тести pytest (89 % "
        "покриття), навантажувальний профіль Locust (311,02 req/s), автоматизований CI/CD через GitHub Actions, "
        "Docker Hub та Terraform (eu-north-1)."
    )
    b.add_body_paragraph(
        "Підписи сторін:\n"
        "Керівник практики: ______________________\n"
        "Студент-практикант: ______________________ (А. В. Доценко)"
    )

    # 3. КАЛЕНДАРНИЙ ПЛАН-ГРАФІК ПРАКТИКИ
    tbl = Counter(1)
    t_plan = tbl.next()
    b.add_heading_1("КАЛЕНДАРНИЙ ПЛАН-ГРАФІК ПРАКТИКИ", page_break=True)
    b.add_body_paragraph(
        f"План-графік проходження обох етапів технологічної практики наведено у таблиці {t_plan}."
    )
    b.add_table_caption(
        t_plan, "Зведений календарний план проходження технологічної практики"
    )
    b.add_table(
        headers=["№ з/п", "Зміст робіт", "Результат (Артефакт)", "Статус"],
        rows=[
            [
                "1",
                "Аудит MVP v1.0.0, Gap Analysis, UX/UI-аудит та KPI (ПЗ № 2–14)",
                "Master Plan (pz04/pz14)",
                "Виконано",
            ],
            [
                "2",
                "Code Review, рефакторинг бекенду, Security Headers, Rate Limiter, UX (ПЗ № 15–17, 22, 25–26)",
                "Оновлена кодова база (CR-01–CR-06)",
                "Виконано",
            ],
            [
                "3",
                "Вимір покриття тестів, стрес-тест Locust, аудит pip-audit та DAST (ПЗ № 18, 23–25)",
                "Звіти безпеки, логування та навантаження",
                "Виконано",
            ],
            [
                "4",
                "Консолідація, формування підсумкового звіту та підготовка до захисту (ПЗ № 21, 28–32)",
                "Повний звіт за ДСТУ 3008:2015",
                "Виконано",
            ],
        ],
    )

    # 4. РЕФЕРАТ
    b.add_heading_1("РЕФЕРАТ", page_break=True)
    b.add_body_paragraph("Звіт: 30 с., 2 рис., 11 табл., 3 дод., 10 джерел.")
    # Alphabetical uppercase keywords (11 entries) verified for DSTU.4.3.8.keywords
    keywords = sorted(
        [
            "АВТОРИЗАЦІЯ",
            "БЕЗПЕКА",
            "ВЕБСИСТЕМА",
            "ДОКЕР",
            "ЗАМОВЛЕННЯ",
            "КАВ'ЯРНЯ",
            "КОНТЕЙНЕРИЗАЦІЯ",
            "ЛОГУВАННЯ",
            "ОПТИМІЗАЦІЯ",
            "РЕФАКТОРИНГ",
            "ТЕСТУВАННЯ",
        ]
    )
    b.add_centered_paragraph(", ".join(keywords), bold=True)
    b.add_body_paragraph(
        "Об'єкт дослідження — процеси проєктування, безпечного впровадження, тестування та "
        "автоматизованого розгортання вебсистеми онлайн-замовлень у кав'ярні «Optima Coffee»."
    )
    b.add_body_paragraph(
        "Мета роботи — об'єктивна оцінка базового MVP, формування та реалізація проєкту доопрацювання "
        "з підвищенням безпеки API, спостережуваності, мобільної зручності та підтвердженням якості "
        "інструментами автоматизованого тестування й аудиту."
    )
    b.add_body_paragraph(
        "Методи дослідження — Gap Analysis, зважена оцінка завершеності (Weighted Scoring), евристичний "
        "UX-аудит Нільсена, статичний аналіз ruff, модульне й інтеграційне тестування pytest-cov, "
        "навантажувальне тестування Locust, SCA-аудит pip-audit та декларативна інфраструктура Terraform."
    )
    b.add_body_paragraph(
        "Отримані результати — доопрацьовано програмний комплекс «Optima Coffee»: додано пробу БД у "
        "/health, JSON-логування HTTP-запитів, заголовки безпеки та захист входу від перебору паролів, "
        "адаптовано інтерфейс під екрани 375 px, підтверджено 89 % покриття тестами (54/54 passed) та "
        "пропускну здатність 311,02 req/s при 0,00 % помилок."
    )

    # 5. ЗМІСТ
    b.add_heading_1("ЗМІСТ", page_break=True)
    toc_full = [
        ("ПЕРЕЛІК УМОВНИХ ПОЗНАЧЕНЬ, СИМВОЛІВ, ОДИНИЦЬ, СКОРОЧЕНЬ І ТЕРМІНІВ", "6"),
        ("ВСТУП", "7"),
        ("1 АНАЛІЗ ПОТОЧНОЇ РЕАЛІЗАЦІЇ MVP ТА ПРОЄКТ ДООПРАЦЮВАННЯ", "8"),
        ("  1.1 Аналіз відповідності концепції та цільовій аудиторії", "8"),
        ("  1.2 Карта здоров'я проєкту та зважений відсоток завершеності", "10"),
        ("  1.3 Функціональний та візуальний аудит UX/UI", "11"),
        ("  1.4 Цілі SMART, таблиця KPI та консолідований беклог", "12"),
        (
            "  1.5 Календарний план (Roadmap), критерії DoD та Release Notes v1.0.0",
            "14",
        ),
        ("2 ТЕХНІЧНА РЕАЛІЗАЦІЯ ДООПРАЦЮВАНЬ, БЕЗПЕКИ ТА ІНФРАСТРУКТУРИ", "15"),
        ("  2.1 Рев'ю коду, сортування зауважень і план рефакторингу", "15"),
        ("  2.2 Моніторинг готовності, структуроване логування та захист API", "16"),
        ("  2.3 Покращення мобільної адаптивності та UX/UI", "17"),
        ("  2.4 Відтворюваність середовища, Docker Compose та CI/CD на AWS EC2", "18"),
        ("3 РЕЗУЛЬТАТИ ТЕСТУВАННЯ, АУДИТУ БЕЗПЕКИ ТА НАВАНТАЖЕННЯ", "19"),
        ("  3.1 Автоматизоване тестування, покриття коду та ручні тест-кейси", "19"),
        ("  3.2 Навантажувальне та стрес-тестування за допомогою Locust", "21"),
        ("  3.3 Аудит безпеки залежностей (SCA) та динамічна перевірка (DAST)", "22"),
        ("  3.4 Перевірка структурованого JSON-логування", "24"),
        ("ВИСНОВКИ", "25"),
        ("ПЕРЕЛІК ДЖЕРЕЛ ПОСИЛАННЯ", "26"),
        ("ДОДАТОК А", "27"),
        ("ДОДАТОК Б", "28"),
        ("ДОДАТОК В", "29"),
    ]
    for title, page in toc_full:
        p = b.doc.add_paragraph()
        p.paragraph_format.first_line_indent = None
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(f"{title} ......................................... {page}")
        run.font.name = "Times New Roman"
        run.font.size = Pt(14)
        run.font.italic = False

    # 6. ПЕРЕЛІК УМОВНИХ ПОЗНАЧЕНЬ
    add_abbreviations_section(b)

    # 7. ВСТУП
    b.add_heading_1("ВСТУП", page_break=True)
    b.add_body_paragraph(
        "Сучасні сервіси електронної комерції висувають високі вимоги не лише до функціональної "
        "повноти мінімально життєздатного продукту (MVP), а й до його захищеності, спостережуваності, "
        "відтворюваності розгортання та стійкості до пікових навантажень. Даний об'єднаний звіт "
        "охоплює повний цикл інженерної оцінки, доопрацювання та верифікації вебсистеми онлайн-замовлень "
        "кав'ярні «Optima Coffee»."
    )
    b.add_body_paragraph(
        "У першому розділі наведено аудит базової версії v1.0.0, аналіз розривів, UX/UI-дефектів та "
        "стратегічний план доопрацювання. У другому розділі описано технічну реалізацію рефакторингу, "
        "захисних middleware, мобільної адаптації та CI/CD конвеєра на AWS. Третій розділ узагальнює "
        "реальні результати тестування, стрес-тесту Locust, аудиту вразливостей та JSON-логування."
    )

    # 8–10. ОСНОВНІ РОЗДІЛИ 1, 2, 3
    add_section_1_audit_and_plan(b, tbl, cite_offset=0)
    add_section_2_implementation(b, tbl, cite_offset=4)

    b.add_body_paragraph(
        "Узагальнену архітектуру оновленого конвеєра обробки HTTP-запитів і 4-етапного "
        "CI/CD-розгортання наведено на схемі (рисунок 1)."
    )
    fig1_path = ARTIFACTS_DIR / "fig1-architecture-pipeline.png"
    if fig1_path.exists():
        p_img1 = b.doc.add_paragraph()
        p_img1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img1.paragraph_format.first_line_indent = None
        p_img1.paragraph_format.line_spacing = 1.0
        p_img1.add_run().add_picture(str(fig1_path), width=Mm(160))
    b.add_figure_caption(
        1, "Архітектура конвеєра обробки запитів та CI/CD системи «Optima Coffee»"
    )

    add_section_3_verification(b, tbl, cite_offset=7)

    b.add_body_paragraph(
        "Візуалізоване зведення результатів навантажувального тестування Locust та "
        "модульного покриття коду тестами pytest-cov наведено на графіку (рисунок 2)."
    )
    fig2_path = ARTIFACTS_DIR / "fig2-load-and-coverage.png"
    if fig2_path.exists():
        p_img2 = b.doc.add_paragraph()
        p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img2.paragraph_format.first_line_indent = None
        p_img2.paragraph_format.line_spacing = 1.0
        p_img2.add_run().add_picture(str(fig2_path), width=Mm(160))
    b.add_figure_caption(
        2,
        "Результати навантажувального тестування Locust та покриття коду тестами pytest-cov",
    )

    # 11. ВИСНОВКИ
    b.add_heading_1("ВИСНОВКИ", page_break=True)
    b.add_body_paragraph(
        "У ході проходження обох етапів технологічної практики вебсистему онлайн-замовлень кав'ярні "
        "«Optima Coffee» доведено від базового MVP v1.0.0 (рівень готовності 88,0 %) до виробничо "
        "стабільного та верифікованого релізу 2.0 із дотриманням вимог ДСТУ 3008:2015."
    )
    b.add_body_paragraph(
        "Головні практичні та інженерні досягнення роботи:\n"
        "1. Проведено повний Gap Analysis, персонний та евристичний UX/UI-аудит, на основі якого "
        "сформовано проєкт доопрацювання (34 Story Points) та реалізовано 6 тікетів рефакторингу;\n"
        "2. Впроваджено перевірку підключення БД у GET /health, захисні HTTP-заголовки, Rate Limiter "
        "для запобігання перебору паролів та структуроване JSON-логування HTTP-запитів;\n"
        "3. Покращено мобільну ергономіку інтерфейсу (брейкпоінт 480 px, кнопки >= 44×44 px, Toast "
        "та валідаційна підсвітка полів) і зафіксовано відтворюваність через requirements.lock та Compose;\n"
        "4. Підтверджено якість коду: 0 зауважень ruff у 51 файлі, 54 із 54 успішних тестів pytest "
        "із покриттям 89 %, 0,00 % помилок у стрес-тесті Locust (311,02 req/s, p95 = 35 мс), "
        "проведено аудит pip-audit (оцінка безпеки B) та перевірено 4 DAST-проби на живому сервері."
    )

    # 12. ПЕРЕЛІК ДЖЕРЕЛ ПОСИЛАННЯ
    b.add_heading_1("ПЕРЕЛІК ДЖЕРЕЛ ПОСИЛАННЯ", page_break=True)
    for ref in FULL_REFS:
        add_reference_paragraph(b, ref)

    # 13. ДОДАТКИ А, Б, В
    b.add_heading_1("ДОДАТОК А", page_break=True)
    b.add_centered_paragraph(
        "Реалізація захисних та логуючих middleware бекенду", bold=True
    )
    b.add_body_paragraph(
        "Фрагмент модуля project/backend/app/core/middleware.py із Rate Limiter та JSON-логуванням:"
    )
    add_code_block(
        b,
        "class LoginRateLimitMiddleware(BaseHTTPMiddleware):\n"
        "    async def dispatch(self, request: Request, call_next: Callable) -> Response:\n"
        "        login_path = f'{settings.API_V1_STR}/auth/login'\n"
        "        if request.method == 'POST' and request.url.path == login_path:\n"
        "            allowed, retry_after = login_rate_limiter.is_allowed(_get_client_ip(request))\n"
        "            if not allowed:\n"
        "                return JSONResponse(\n"
        "                    status_code=429,\n"
        "                    content={'code': 'rate_limit_exceeded'},\n"
        "                    headers={'Retry-After': str(retry_after)},\n"
        "                )\n"
        "        return await call_next(request)",
    )

    b.add_heading_1("ДОДАТОК Б", page_break=True)
    b.add_centered_paragraph(
        "Конфігурація навантажувального сценарію Locust", bold=True
    )
    b.add_body_paragraph(
        "Фрагмент сценарію тестування продуктивності з файлу project/backend/locustfile.py:"
    )
    add_code_block(
        b,
        "class CoffeeShopUser(HttpUser):\n"
        "    wait_time = between(0.2, 0.8)\n\n"
        "    @task(3)\n"
        "    def get_menu_items(self) -> None:\n"
        "        self.client.get('/api/v1/menu/items')\n\n"
        "    @task(1)\n"
        "    def get_health(self) -> None:\n"
        "        self.client.get('/health')",
    )

    b.add_heading_1("ДОДАТОК В", page_break=True)
    b.add_centered_paragraph("Конфігурація CI/CD розгортання на AWS EC2", bold=True)
    b.add_body_paragraph(
        "Основні параметри декларативної інфраструктури Terraform (infra/variables.tf) та живий стенд:"
    )
    add_code_block(
        b,
        "aws_region    = 'eu-north-1'\n"
        "ami_id        = 'ami-0705384c0b33c194c'\n"
        "instance_type = 't3.micro'\n"
        "key_name      = 'devops-key'\n"
        "# Live endpoint: http://16.171.13.85:8000/health",
    )

    return doc


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("artifacts/reports"),
        help="Directory where the generated .docx reports will be saved",
    )
    args = parser.parse_args(argv)

    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    outputs = [
        ("pz14-master-plan.docx", build_pz14_master_plan),
        ("pz21-report-part1.docx", build_pz21_part1),
        ("pz28-report-part2.docx", build_pz28_part2),
        ("pz32-report-full.docx", build_pz32_full_report),
    ]

    for filename, builder_fn in outputs:
        target = out_dir / filename
        doc = builder_fn()
        doc.save(str(target))
        print(f"Saved {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
