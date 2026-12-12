"""PDF-резюме открывается и не расходится с сайтом."""
from __future__ import annotations

import io
import re
from urllib.parse import urljoin

from pypdf import PdfReader


def _resume_text(page, base_url) -> tuple[object, str]:
    response = page.request.get(f"{base_url}/resume.pdf")
    assert response.status == 200
    assert "application/pdf" in response.headers.get("content-type", "")
    reader = PdfReader(io.BytesIO(response.body()))
    return reader, "\n".join(p.extract_text() or "" for p in reader.pages)


def test_resume_pdf_is_valid(page, base_url):
    reader, text = _resume_text(page, base_url)
    assert len(reader.pages) == 1
    assert "Ниточкин" in text


def test_resume_copy_matches_site(open_page, base_url):
    page = open_page("/")
    reader, text = _resume_text(page, base_url)
    flat = re.sub(r"\s+", " ", text)

    role = page.locator(".hero-role").inner_text()
    location = page.locator(".hero-portrait figcaption").inner_text().split(" · ", 1)[0]
    assert role in flat
    assert "Middle QA" in role
    assert len(flat.split()) <= 330, "PDF перегружен; оставьте подробности в кейсах"
    assert location == "Беларусь" and location in flat
    assert "Краснодар" not in flat
    assert page.locator(".hero-focus").inner_text() in flat
    assert "с 13 до 33 сценариев" in flat and "За сутки самостоятельно" in flat
    assert "с 85 до 43–45 секунд" in flat and "200+ тест-кейсов" in flat
    assert "QA Automation Engineer" not in flat
    assert "QA Studio" not in flat and "Финтех-платформа для выплат" in flat
    assert page.locator("#about p").inner_text() in flat
    assert "без привязки к провайдеру" in flat
    assert "фриланс-фотографом" not in flat
    assert "ПУ-60" not in flat
    assert "секретарь-референт" not in flat
    assert "github.com/IgornitQA" in flat or "IgornitQA" in flat

    canonical = page.locator("link[rel='canonical']").get_attribute("href")
    case_paths = [
        page.locator(f'.case-card[href*="{slug}.html"]').get_attribute("href").split("?")[0]
        for slug in ("api-regression", "happy-path-bot")
    ]
    link_targets = {
        annotation.get_object().get("/A", {}).get("/URI")
        for annotation in reader.pages[0].get("/Annots", [])
    }
    hh = page.locator("#contact a[href^='https://hh.ru/resume/']").get_attribute("href")
    assert hh == "https://hh.ru/resume/38881c1aff109d8a0a0039ed1f4a6d58714e41"
    assert hh in link_targets
    assert not any(url and url.startswith("tel:") for url in link_targets)
    for case_path in case_paths:
        assert urljoin(canonical, case_path) in link_targets
    for selector in ("#contact .contact-primary", "#contact a[href^='mailto:']"):
        assert page.locator(selector).first.get_attribute("href") in link_targets


def test_resume_contacts_match_site(open_page, base_url):
    page = open_page("/")
    email = page.locator("[data-copy-email]").get_attribute("data-copy-email")
    telegram = page.locator("a[href^='https://t.me/']").first.get_attribute("href").rsplit("/", 1)[-1]

    _, text = _resume_text(page, base_url)
    flat = re.sub(r"\s+", "", text)

    assert email in flat, f"email {email} с сайта нет в PDF"
    assert telegram in flat, f"Telegram @{telegram} с сайта нет в PDF"


def test_resume_links_use_versioned_url(open_page):
    page = open_page("/")
    hrefs = page.eval_on_selector_all("a[href*='resume.pdf']", "a => a.map(x => x.getAttribute('href'))")
    assert hrefs, "на главной нет ссылки на PDF"
    assert len(set(hrefs)) == 1, f"ссылки на PDF ведут на разные версии: {hrefs}"
    assert re.search(r"resume\.pdf\?v=\S+", hrefs[0]), f"ссылка на PDF без версии — браузер может отдать старый файл из кеша: {hrefs[0]}"
