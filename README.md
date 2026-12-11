# Игорь Ниточкин · Инженер по тестированию (Middle QA)

Персональное портфолио инженера по тестированию (QA Engineer): функциональное и интеграционное тестирование финтех-продукта, REST API, SQL, UI/API-автоматизация. Статический сайт для GitHub Pages без сборки, внешних библиотек, аналитики и форм сбора данных.

## Локальный просмотр

Из корня репозитория:

```sh
python -m http.server 4173 --bind 127.0.0.1
```

Открыть http://127.0.0.1:4173/ в браузере.

## Структура

- `index.html` — главная страница, опыт, образование, инструменты и контакты.
- `cases/payout-investigation.html` — обезличенный кейс диагностики выплаты по реестру.
- `cases/api-regression.html` — кейс: фикстуры, контракты, постусловия в БД и отчётность.
- `cases/ai-in-qa.html` — кейс: ревью требований, тест-дизайн, автотесты и диагностика с AI.
- `cases/happy-path-bot.html` — кейс: подготовка тестовой документации и связь Яндекс Трекера с Test IT.
- `styles.css` — оформление и адаптивная вёрстка.
- `script.js` — мобильная навигация, копирование email, год в подвале.
- `resume.pdf` — одностраничное резюме; собирается `tools/build_resume.py` (`uv run --no-project --with reportlab python tools/build_resume.py`). Шрифт — Segoe UI; если файлов нет, берётся Noto Sans. Повторная сборка того же текста даёт тот же файл. Ручной workflow `.github/workflows/rebuild-resume-pdf.yml` сам поднимает `?v=` в ссылках, если PDF изменился.
- `avatar.png`, `mark.svg` — фотография и значок сайта.

## Автотесты сайта

[![Автотесты сайта](https://github.com/IgornitQA/IgornitQA.github.io/actions/workflows/site-tests.yml/badge.svg)](https://github.com/IgornitQA/IgornitQA.github.io/actions/workflows/site-tests.yml)

pytest + Playwright в `tests/`: страницы открываются без ошибок консоли и битых запросов; внутренние ссылки, якоря и ресурсы отвечают 200; нет горизонтального скролла на телефоне, планшете и десктопе; мобильное меню и копирование email работают; axe-core без нарушений serious/critical; PDF-резюме валидно, а email и Telegram в нём совпадают с сайтом. CI гоняет набор на каждый push и PR, по понедельникам — по опубликованному сайту вместе с внешними ссылками.

Общее для обеих систем — из корня репозитория:

```sh
cd tests
python -m venv .venv
```

Windows (cmd или PowerShell; в cmd для переменной окружения используйте `set SITE_URL=https://igornitqa.github.io&&`):

```sh
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/python -m playwright install chromium
.venv/Scripts/python -m pytest
```

```powershell
$env:SITE_URL = "https://igornitqa.github.io"; .venv/Scripts/python -m pytest -m ""
```

Linux и macOS:

```sh
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python -m pytest
SITE_URL=https://igornitqa.github.io .venv/bin/python -m pytest -m ""
```

`pytest` без `SITE_URL` поднимает локальный сервер сам. Прогон с `SITE_URL` идёт по опубликованному сайту и включает внешние ссылки.

Опубликованная версия: https://igornitqa.github.io/. Закрытый код, внутренние адреса и данные пользователей на сайт не попадают.

## Редакционная проверка резюме

На первом экране видны роль, специализация, ссылка на кейс, PDF и Telegram. PDF: одна страница, короткие пункты и не более 330 слов извлечённого текста (включая контакты). Подробности и технические примеры идут в кейсы. При изменении роли или локации сравнить лендинг, PDF и открытую шапку GitHub-профиля. Длительность коммерческой автоматизации указывать только с подтверждённой даты.
