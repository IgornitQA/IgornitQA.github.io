"""Собирает resume.pdf из текста ниже.

Запуск из корня репозитория:
    uv run --no-project --with reportlab python tools/build_resume.py

Шрифт — Segoe UI из Windows. Если этих файлов нет, берётся Noto Sans.
Свой каталог с segoeui.ttf и segoeuib.ttf — через RESUME_FONT_DIR.
"""
from __future__ import annotations

import os
from pathlib import Path

from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "resume.pdf"
FONT_DIR = Path(os.getenv("RESUME_FONT_DIR", r"C:\Windows\Fonts"))

INK = HexColor("#172C2C")
ACCENT = HexColor("#287465")
MUTED = HexColor("#475B56")
RULE = HexColor("#CDDBD7")

NAME = "Игорь Ниточкин"
HEADLINE = "Инженер по тестированию (Middle QA)"
SPECIALTY = "Финтех · REST API · Банковские и налоговые интеграции"

CONTACTS = [
    "Беларусь · UTC+3 · Удалённая работа",
    '<a href="mailto:initochkin@yandex.ru">initochkin@yandex.ru</a> · '
    '<a href="tel:+79654591381">+7 965 459-13-81</a> · '
    '<a href="https://t.me/i_nitochkin">Telegram @i_nitochkin</a>',
    '<a href="https://igornitqa.github.io/">igornitqa.github.io</a> · '
    '<a href="https://github.com/IgornitQA">GitHub / IgornitQA</a> · '
    '<a href="https://hh.ru/resume/306d67f1ff0e94d76b0039ed1f4e475a566e42">Резюме на hh.ru</a>',
]

ABOUT = (
    "Тестирую выплаты, регистрацию и идентификацию пользователей в вебе и на Android. "
    "При разборе дефектов сопоставляю запросы к API, события в логах и записи в БД. "
    "Пишу на Python автотесты и инструменты для команды QA."
)

KEY_RESULTS = [
    '<b>Расширил <a href="https://igornitqa.github.io/cases/api-regression.html" color="#287465"><u>API-регресс</u></a> '
    'с 13 до 33 сценариев.</b> В одном из 20 новых тестов проверяю удаление профиля. '
    'Через SQL сверяю значение поля телефона в БД с ожидаемым.',
    "<b>Сократил время E2E-теста регистрации с 85 до 43–45 секунд.</b> "
    "На тестовом стенде изменил ожидание кода подтверждения и убрал повторные действия.",
    '<b>Собрал базу из 100+ тест-кейсов</b> и инициировал переход на Test IT. '
    'Написал <a href="https://igornitqa.github.io/cases/happy-path-bot.html" color="#287465"><u>Happy Path Bot</u></a>. '
    'Бот готовит черновики по задачам Яндекс Трекера и ищет дубли.',
]

COMPANY = "QUGO"
ROLES = [
    ("Middle QA Engineer", "{PROMOTED} — настоящее время"),
    ("Junior QA Engineer", "Апрель 2025 — {PROMOTED_LOWER}"),
]
PROMOTED = "Октябрь 2026"
COMPANY_DESCRIPTION = "Финтех-платформа для выплат самозанятым"

RESPONSIBILITIES = [
    "Провожу интеграционное тестирование выплат на карты по реестрам. "
    "Самостоятельно тестировал сценарии работы с единым налоговым счётом (ЕНС).",
    "До разработки изучаю требования и макеты. Веду регресс регистрации, авторизации "
    "и идентификации (KYC). На Android проверяю пуш-уведомления и смену ориентации экрана.",
    "Настроил запуск smoke-тестов регистрации и авторизации в GitLab CI. "
    "Для API-тестов готовлю данные через фикстуры и проверяю контракты ответов с помощью Pydantic.",
]

SKILLS = [
    ("Web и API", "Postman, Swagger / OpenAPI, DevTools, Test IT, Яндекс Трекер, Figma"),
    ("Данные и логи", "SQL, PostgreSQL, MySQL, Graylog, OpenSearch, Grafana, Loki"),
    ("Автоматизация", "Python, pytest, Playwright, Pydantic, Allure, Git, GitLab CI, Docker, uv"),
]

PROJECTS = (
    "Разрабатываю прототип системы управления тест-кейсами и прогонами. "
    "В проекте <b>qa-kit</b> проверяю, как ИИ-ассистенты анализируют требования и разбирают дефекты."
)

EDUCATION = [
    "<b>QA Studio</b> · ручное тестирование (2025), автоматизация на Python (2026).",
    "Среднее специальное образование · Английский A1, читаю техническую документацию.",
]


def _nbsp(text: str) -> str:
    return text.replace(" — ", " — ")


def _font_files() -> tuple[Path, Path, str, str]:
    regular = FONT_DIR / "segoeui.ttf"
    bold = FONT_DIR / "segoeuib.ttf"
    if regular.is_file() and bold.is_file():
        return regular, bold, "Segoe", "Segoe-Bold"
    noto = Path("/usr/share/fonts/truetype/noto")
    regular, bold = noto / "NotoSans-Regular.ttf", noto / "NotoSans-Bold.ttf"
    if regular.is_file() and bold.is_file():
        return regular, bold, "NotoSans", "NotoSans-Bold"
    raise SystemExit(f"Нужны segoeui.ttf и segoeuib.ttf в {FONT_DIR}.")


def _styles(font: str, font_bold: str) -> dict[str, ParagraphStyle]:
    base = ParagraphStyle("base", fontName=font, fontSize=10.6, leading=15, textColor=INK)
    return {
        "name": ParagraphStyle("name", base, fontName=font_bold, fontSize=27, leading=33),
        "headline": ParagraphStyle("headline", base, fontName=font_bold, fontSize=15,
                                   leading=21, textColor=ACCENT, spaceBefore=1),
        "specialty": ParagraphStyle("specialty", base, fontName=font_bold, leading=16),
        "meta": ParagraphStyle("meta", base, fontSize=10.1, leading=15.5, textColor=MUTED),
        "section": ParagraphStyle("section", base, fontName=font_bold, fontSize=13,
                                  leading=18, textColor=ACCENT, spaceBefore=12, spaceAfter=5),
        "company": ParagraphStyle("company", base, fontSize=11, leading=17, spaceAfter=2),
        "body": base,
        "bullet": ParagraphStyle("bullet", base, leftIndent=13, bulletIndent=1, spaceBefore=5,
                                 bulletFontName=font_bold, bulletColor=ACCENT, bulletFontSize=10),
        "small": ParagraphStyle("small", base, fontSize=10.2, leading=15.5),
    }


def build(out: Path | None = None) -> Path:
    # Одинаковый текст и шрифт дают одинаковые байты: без этого CreationDate
    # и id документа меняются на каждом запуске и workflow коммитит PDF зря.
    rl_config.invariant = 1
    destination = OUT if out is None else Path(out)
    regular_path, bold_path, font, font_bold = _font_files()
    pdfmetrics.registerFont(TTFont(font, str(regular_path)))
    pdfmetrics.registerFont(TTFont(font_bold, str(bold_path)))
    pdfmetrics.registerFontFamily(font, normal=font, bold=font_bold)
    s = _styles(font, font_bold)

    roles = [
        f"<b>{title}</b> · {dates.format(PROMOTED=PROMOTED, PROMOTED_LOWER=PROMOTED.lower())}"
        for title, dates in ROLES
    ]
    story = [
        Paragraph(NAME, s["name"]),
        Paragraph(HEADLINE, s["headline"]),
        Paragraph(SPECIALTY, s["specialty"]),
        Spacer(1, 6),
        *[Paragraph(line, s["meta"]) for line in CONTACTS],
        HRFlowable(width="100%", thickness=0.8, color=RULE, spaceBefore=10, spaceAfter=10),
        Paragraph(ABOUT, s["body"]),
        Paragraph("Опыт работы", s["section"]),
        Paragraph(f"<b>{COMPANY}</b> · {COMPANY_DESCRIPTION}", s["company"]),
        *[Paragraph(role, s["meta"]) for role in roles],
        *[Paragraph(_nbsp(text), s["bullet"], bulletText="•") for text in RESPONSIBILITIES],
        Paragraph("Результаты в QUGO", s["section"]),
        *[Paragraph(_nbsp(text), s["bullet"], bulletText="•") for text in KEY_RESULTS],
        Paragraph("Инструменты", s["section"]),
        *[Paragraph(f"<b>{group}</b> · {items}", s["small"]) for group, items in SKILLS],
        Paragraph("Личные проекты", s["section"]),
        Paragraph(PROJECTS, s["small"]),
        Paragraph("Образование и языки", s["section"]),
        *[Paragraph(text, s["small"]) for text in EDUCATION],
    ]
    doc = SimpleDocTemplate(
        str(destination), pagesize=A4,
        leftMargin=15 * mm, rightMargin=15 * mm, topMargin=12 * mm, bottomMargin=12 * mm,
        title=f"{NAME} — {HEADLINE}",
        author=NAME,
        subject="Финтех, выплаты и интеграции, REST API, SQL",
        invariant=1,
    )
    doc.build(story)
    return destination


if __name__ == "__main__":
    print(build())
