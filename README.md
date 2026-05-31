# 🕸️ Демо-парсер каталога книг

Пример веб-скрейпера на **Python** (`requests` + `BeautifulSoup`). Собирает каталог книг с сайта [books.toscrape.com](https://books.toscrape.com) — учебной «песочницы», созданной специально для практики парсинга, — проходит по страницам и выгружает данные в **CSV** и **JSON**.

## ✨ Что внутри
- Пагинация (обход N страниц каталога)
- Сбор по каждой книге: **название, цена, рейтинг, наличие, ссылка**
- Повторные попытки при сбоях сети + вежливые задержки между запросами
- Экспорт в **CSV** и **JSON**
- Удобный CLI на `argparse`

## 🛠️ Стек
`Python` · `requests` · `BeautifulSoup4` · `argparse` · `csv` / `json`

## 🚀 Запуск
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python scraper.py --pages 3 --format both
# результат → data/books.csv и data/books.json
```

### Параметры
| Флаг | Описание | По умолчанию |
|------|----------|--------------|
| `--pages` | сколько страниц обойти | `3` |
| `--format` | `csv` / `json` / `both` | `both` |
| `--output` | папка для результатов | `data` |

## 📄 Пример результата
Фрагмент `data/sample_books.json`:
```json
{
  "title": "A Light in the Attic",
  "price": 51.77,
  "rating": 3,
  "availability": "In stock",
  "url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
}
```

> ⚖️ Парсинг выполняется только для учебного сайта books.toscrape.com, который прямо предназначен для этой цели. При работе с реальными проектами всегда учитываются `robots.txt` и условия использования сайта.
