"""
Демо-парсер каталога книг с сайта books.toscrape.com.

books.toscrape.com — учебный сайт-«песочница», созданный специально
для практики веб-скрейпинга, поэтому парсинг здесь полностью легален.

Что делает скрипт:
- проходит по страницам каталога (с пагинацией);
- собирает по каждой книге: название, цену, рейтинг, наличие, ссылку;
- сохраняет результат в CSV и/или JSON.

Запуск:
    python scraper.py --pages 3 --format both
    python scraper.py --pages 50 --format csv --output data
"""

import argparse
import csv
import json
import logging
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/catalogue/page-{page}.html"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; PortfolioScraperDemo/1.0; "
        "+https://github.com/srgchprnn-ops/web-scraper-demo)"
    )
}
RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)


@dataclass
class Book:
    """Одна позиция каталога."""

    title: str
    price: float
    rating: int
    availability: str
    url: str


def fetch(url: str, session: requests.Session, retries: int = 3) -> str | None:
    """Загружает страницу с повторными попытками при сбоях сети."""
    for attempt in range(1, retries + 1):
        try:
            resp = session.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            resp.encoding = "utf-8"
            return resp.text
        except requests.RequestException as exc:
            logger.warning("Попытка %s/%s не удалась для %s: %s", attempt, retries, url, exc)
            time.sleep(2 * attempt)
    logger.error("Не удалось загрузить страницу: %s", url)
    return None


def parse_books(html: str) -> list[Book]:
    """Извлекает книги из HTML одной страницы каталога."""
    soup = BeautifulSoup(html, "html.parser")
    books: list[Book] = []
    for pod in soup.select("article.product_pod"):
        link = pod.select_one("h3 a")
        title = link["title"].strip()
        rel_url = link["href"].replace("../../../", "")
        url = f"https://books.toscrape.com/catalogue/{rel_url}"

        price_text = pod.select_one("p.price_color").get_text(strip=True)
        # Убираем валютный символ и приводим к числу
        price = float(price_text.replace("£", "").replace("Â", "").strip())

        rating_word = pod.select_one("p.star-rating")["class"][1]
        rating = RATING_MAP.get(rating_word, 0)

        availability = pod.select_one("p.instock.availability").get_text(strip=True)

        books.append(Book(title, price, rating, availability, url))
    return books


def scrape(pages: int) -> list[Book]:
    """Проходит по N страницам каталога и собирает все книги."""
    all_books: list[Book] = []
    with requests.Session() as session:
        for page in range(1, pages + 1):
            url = BASE_URL.format(page=page)
            logger.info("Страница %s/%s ...", page, pages)
            html = fetch(url, session)
            if html is None:
                continue
            page_books = parse_books(html)
            if not page_books:
                logger.info("Книги закончились — останавливаюсь на странице %s", page)
                break
            all_books.extend(page_books)
            time.sleep(0.5)  # вежливая задержка между запросами
    return all_books


def save_csv(books: list[Book], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "price", "rating", "availability", "url"])
        writer.writeheader()
        for book in books:
            writer.writerow(asdict(book))
    logger.info("Сохранено %s записей → %s", len(books), path)


def save_json(books: list[Book], path: Path) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump([asdict(b) for b in books], f, ensure_ascii=False, indent=2)
    logger.info("Сохранено %s записей → %s", len(books), path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Демо-парсер каталога книг books.toscrape.com")
    parser.add_argument("--pages", type=int, default=3, help="сколько страниц обойти (по умолчанию 3)")
    parser.add_argument(
        "--format",
        choices=["csv", "json", "both"],
        default="both",
        help="формат вывода (по умолчанию both)",
    )
    parser.add_argument("--output", default="data", help="папка для результатов (по умолчанию data)")
    args = parser.parse_args()

    books = scrape(args.pages)
    if not books:
        logger.error("Ничего не собрано.")
        return 1

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.format in ("csv", "both"):
        save_csv(books, out_dir / "books.csv")
    if args.format in ("json", "both"):
        save_json(books, out_dir / "books.json")

    logger.info("Готово! Всего собрано книг: %s", len(books))
    return 0


if __name__ == "__main__":
    sys.exit(main())
