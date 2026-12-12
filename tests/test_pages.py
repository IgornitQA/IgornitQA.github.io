"""Страницы открываются без ошибок и содержат обязательную разметку."""
from __future__ import annotations

import re

import pytest

from conftest import PAGES, ROOT


@pytest.mark.parametrize("path", PAGES)
def test_page_loads_without_errors(open_page, path):
    page = open_page(path)
    page.wait_for_load_state("networkidle")

    assert "Ниточкин" in page.title()
    assert page.locator("html").get_attribute("lang") == "ru"
    assert page.locator("h1").count() == 1, "на странице должен быть ровно один h1"
    assert page.locator('meta[name="description"]').get_attribute("content"), "нет meta description"
    assert not open_page.problems, "\n".join(open_page.problems)


@pytest.mark.parametrize("path", PAGES)
def test_images_have_alt(open_page, path):
    page = open_page(path)
    without_alt = page.eval_on_selector_all("img", "imgs => imgs.filter(i => !i.hasAttribute('alt')).map(i => i.src)")
    assert not without_alt, f"картинки без alt: {without_alt}"


def test_every_case_page_is_linked_from_main(open_page):
    page = open_page("/")
    linked = {href.split("?")[0] for href in page.eval_on_selector_all("a[href*='cases/']", "a => a.map(x => x.getAttribute('href'))")}
    existing = {f"cases/{p.name}" for p in (ROOT / "cases").glob("*.html")}
    orphans = sorted(existing - linked)
    assert not orphans, f"страницы кейсов без ссылки с главной: {orphans}"


ROLE = "Инженер по тестированию (Middle QA)"


def test_headline_matches_experience_grade(open_page):
    page = open_page("/")
    body = page.locator("body").inner_text()

    assert ROLE in page.title()
    assert page.locator(".hero-role").inner_text() == ROLE
    assert "QA Automation Engineer" not in page.title()
    assert "QA Automation Engineer" not in body
    assert "Junior QA Engineer" in body
    assert "Беларусь" in page.locator(".hero-portrait figcaption").inner_text()
    assert "Краснодар" not in body
    summary = page.locator(".run-summary").inner_text()
    assert "13 → 33" in summary and "Добавил 20 сценариев" in summary
    assert "85 → 43–45 с" in summary and "200+" in summary
    assert "Middle QA Engineer" == page.locator(".role").inner_text()


def test_hero_leads_to_api_and_payout_cases(open_page):
    page = open_page("/")
    hero_link = page.get_by_role("link", name="Смотреть кейсы")
    assert hero_link.get_attribute("href") == "#case"
    hero_link.click()
    assert page.url.endswith("#case")
    cases = page.locator("#case .case-card")
    assert cases.nth(0).get_attribute("href").split("?")[0] == "cases/api-regression.html"
    assert cases.nth(1).get_attribute("href").split("?")[0] == "cases/payout-investigation.html"


def test_telegram_is_next_to_pdf_and_github_is_in_contacts(open_page):
    page = open_page("/")
    actions = page.locator(".hero-contact-actions")
    assert actions.locator("a[download]").count() == 1
    telegram = actions.get_by_role("link", name="Написать в Telegram")
    assert telegram.get_attribute("href") == page.locator("#contact .contact-primary").get_attribute("href")
    assert page.locator("#contact a[href='https://github.com/IgornitQA']").count() == 1


def test_about_and_experience_are_concise(open_page):
    page = open_page("/")
    block = page.locator("#about")
    assert block.locator("h2").inner_text() == "О себе"
    assert "До IT работал фотографом" in block.inner_text()
    assert "увлекаюсь боксом" in block.inner_text()
    assert "За сутки самостоятельно протестировал" in page.locator("#experience").inner_text()
    assert page.locator("#approach, #education").count() == 0


@pytest.mark.parametrize("path", PAGES)
def test_public_copy_does_not_name_employer_or_training(open_page, path):
    page = open_page(path)
    text = page.content().lower()
    if path == "/":
        assert page.locator(".company h3").inner_text() == "Финтех-платформа"
    assert "учебных примерах" not in text
    assert "qa studio" not in text


@pytest.mark.parametrize("path", PAGES)
def test_initials_mark_is_labeled(open_page, path):
    page = open_page(path)
    mark = page.locator(".brand-mark abbr")
    assert mark.inner_text() == "ин."
    assert mark.get_attribute("title") == "Инициалы: Игорь Ниточкин"
    assert "Игорь Ниточкин" in page.locator(".brand").inner_text()


def test_footer_year_is_current(open_page):
    import datetime as dt

    page = open_page("/")
    assert page.locator("[data-year]").first.inner_text() == str(dt.date.today().year)


@pytest.mark.parametrize("path", PAGES)
def test_no_placeholder_text(open_page, path):
    text = open_page(path).locator("body").inner_text()
    found = re.findall(r"\b(?:TODO|TBD|lorem ipsum|undefined|NaN|null)\b", text, flags=re.I)
    assert not found, f"служебный текст на странице: {found}"
