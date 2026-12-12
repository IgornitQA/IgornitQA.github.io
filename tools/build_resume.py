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
    '<a href="https://t.me/i_nitochkin">Telegram @i_nitochkin</a>',
    '<a href="https://igornitqa.github.io/">igornitqa.github.io</a> · '
    '<a href="https://github.com/IgornitQA">GitHub / IgornitQA</a> · '
    '<a href="https://hh.ru/resume/38881c1aff109d8a0a0039ed1f4a6d58714e41">Резюме на hh.ru</a>',
]

INTRO = (
    "В финтехе вырос с Junior до Middle QA. Самостоятельно веду тестирование выплат, "
    "регистрации и идентификации пользователей (KYC) от ревью требований до релиза."
)

FOCUS = (
    "Проверяю банковские и налоговые интеграции, расследую сбои на проде. "
    "Пишу на Python автотесты для API и интерфейса."
)

KEY_RESULTS = [
    "С нуля собрал для команды <b>базу из 200+ тест-кейсов</b> по пользовательским сценариям. "
    "Инициировал переход на новую TMS.",
    "<b>За сутки самостоятельно протестировал весь эпик</b> по налоговой интеграции.",
    "<b>Автоматизировал smoke-проверки</b> регистрации и авторизации на проде.",
    '<b>Расширил <a href="https://igornitqa.github.io/cases/api-regression.html" color="#287465"><u>API-регресс</u></a> '
    'с 13 до 33 сценариев.</b> Сократил время одного E2E-теста регистрации на стенде с 85 до 43–45 секунд.',
    '<b>Разработал для команды <a href="https://igornitqa.github.io/cases/happy-path-bot.html" color="#287465"><u>бота</u></a></b>, '
    'который готовит черновики тест-кейсов по задачам и ищет дубли в TMS.',
]

PROJECTS = (
    "Разрабатываю собственную TMS и бота для ревью автотестов. Собираю единый набор правил "
    "для QA-агентов, чтобы работать с разными моделями без привязки к провайдеру."
)

SKILLS = [
    ("Тестирование", "Web, Android, REST API, Postman, Swagger, DevTools, Test IT"),
    ("Данные и логи", "SQL, PostgreSQL, MySQL, Graylog, OpenSearch"),
    ("Автоматизация", "Python, pytest, Playwright, GitLab CI, Docker, Allure"),
]

ABOUT = (
    "До IT работал фотографом. В QA меня зацепило, что по одной мелкой детали можно найти "
    "причину сложного сбоя. Вне работы провожу время с семьёй и увлекаюсь боксом."
)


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
    base = ParagraphStyle("base", fontName=font, fontSize=11.2, leading=16.5, textColor=INK)
    return {
        "name": ParagraphStyle("name", base, fontName=font_bold, fontSize=27, leading=33),
        "headline": ParagraphStyle("headline", base, fontName=font_bold, fontSize=15,
                                   leading=21, textColor=ACCENT, spaceBefore=1),
        "specialty": ParagraphStyle("specialty", base, fontName=font_bold, leading=16),
        "meta": ParagraphStyle("meta", base, fontSize=10.1, leading=15.5, textColor=MUTED),
        "section": ParagraphStyle("section", base, fontName=font_bold, fontSize=13,
                                  leading=18, textColor=ACCENT, spaceBefore=16, spaceAfter=6),
        "company": ParagraphStyle("company", base, fontSize=11, leading=17, spaceAfter=2),
        "body": base,
        "bullet": ParagraphStyle("bullet", base, leftIndent=13, bulletIndent=1, spaceBefore=7,
                                 bulletFontName=font_bold, bulletColor=ACCENT, bulletFontSize=10),
        "small": ParagraphStyle("small", base, fontSize=10.6, leading=17),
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

    story = [
        Paragraph(NAME, s["name"]),
        Paragraph(HEADLINE, s["headline"]),
        Paragraph(SPECIALTY, s["specialty"]),
        Spacer(1, 6),
        *[Paragraph(line, s["meta"]) for line in CONTACTS],
        HRFlowable(width="100%", thickness=0.8, color=RULE, spaceBefore=10, spaceAfter=10),
        Paragraph(INTRO, s["body"]),
        Paragraph("Опыт работы", s["section"]),
        Paragraph("<b>Финтех-платформа для выплат</b> · Апрель 2025 — настоящее время", s["company"]),
        Paragraph(FOCUS, s["body"]),
        *[Paragraph(_nbsp(text), s["bullet"], bulletText="•") for text in KEY_RESULTS],
        Paragraph("Проекты", s["section"]),
        Paragraph(PROJECTS, s["body"]),
        Paragraph("Стек", s["section"]),
        *[Paragraph(f"<b>{group}</b> · {items}", s["small"]) for group, items in SKILLS],
        Paragraph("О себе", s["section"]),
        Paragraph(ABOUT, s["body"]),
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
