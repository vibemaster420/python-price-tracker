import csv
import os
from datetime import datetime
import requests
from bs4 import BeautifulSoup

TARGET_URL = "https://books.toscrape.com/catalogue/category/books/science-fiction_16/index.html"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}


def fetch_products(url: str) -> list[dict]:
    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()
    response.encoding = "utf-8"

    soup = BeautifulSoup(response.text, "html.parser")
    items = soup.select("article.product_pod")
    rating_map = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
    products = []

    for item in items:
        title = item.h3.a["title"].strip()
        raw_price = item.select_one("p.price_color").get_text(strip=True)
        price = float(raw_price.replace("£", "").replace("$", "").strip())

        availability = item.select_one("p.instock.availability").get_text(strip=True)
        rating_classes = item.select_one("p.star-rating")["class"]
        rating_word = next((c for c in rating_classes if c in rating_map), "Zero")

        products.append({
            "title": title,
            "price_gbp": price,
            "rating": f"{rating_map.get(rating_word, 0)}/5",
            "availability": availability,
            "scraped_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    return sorted(products, key=lambda x: x["price_gbp"])


def save_to_csv(products: list[dict]) -> str:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"price_report_{timestamp}.csv"

    base_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
    output_dir = os.path.join(base_dir, "output")

    try:
        os.makedirs(output_dir, exist_ok=True)
        filepath = os.path.join(output_dir, filename)
    except OSError:
        filepath = filename

    with open(filepath, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=products[0].keys())
        writer.writeheader()
        writer.writerows(products)

    return filepath


if __name__ == "__main__":
    print("Starting automated price extraction...")
    catalog = fetch_products(TARGET_URL)

    print(f"\nExtracted {len(catalog)} items (sorted by lowest price):\n")
    for idx, prod in enumerate(catalog[:5], start=1):
        print(f"{idx}. {prod['title'][:42]:<42} | £{prod['price_gbp']:>6.2f} | {prod['rating']}")

    avg_price = sum(p["price_gbp"] for p in catalog) / len(catalog)
    print(f"\nAverage category price: £{avg_price:.2f}")

    saved_path = save_to_csv(catalog)
    print(f"Report saved successfully to: {saved_path}")
