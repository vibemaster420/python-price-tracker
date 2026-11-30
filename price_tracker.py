import csv
import os
from datetime import datetime
import requests
from bs4 import BeautifulSoup

URL = "https://books.toscrape.com/catalogue/category/books/science_22/index.html"
OUTPUT_DIR = "/storage/emulated/0/Download/PriceTracker_Output"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "catalogo_precios.csv")


def scrape_products(url):
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    items = soup.select("article.product_pod")
    products = []

    for item in items:
        title = item.h3.a["title"].strip()
        raw_price = item.select_one("p.price_color").text.strip()
        price = float(raw_price.replace("£", "").replace("Â", ""))
        stock = item.select_one("p.instock.availability").text.strip()

        products.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "title": title,
            "price_gbp": price,
            "stock": stock,
        })

    return products


def save_to_csv(products, filepath):
    if not products:
        print("No se encontraron productos.")
        return

    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    keys = products[0].keys()
    with open(filepath, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=keys)
        writer.writeheader()
        writer.writerows(products)


if __name__ == "__main__":
    print("Iniciando extracción de datos...")
    data = scrape_products(URL)
    save_to_csv(data, OUTPUT_FILE)

    print(f"¡Éxito! {len(data)} productos guardados en:\n{OUTPUT_FILE}\n")
    print("--- Top 5 más económicos ---")
    for prod in sorted(data, key=lambda x: x["price_gbp"])[:5]:
        print(f"• {prod['title'][:40]}... -> £{prod['price_gbp']:.2f}")
