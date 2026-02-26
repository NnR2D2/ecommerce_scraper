import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"
HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

def scrape_page(page_number):
    url = BASE_URL.format(page_number)
    
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error fetching page {page_number}: {e}")
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    products = []

    for item in soup.find_all("article", class_="product_pod"):
        title = item.h3.a["title"]
        price = item.find("p", class_="price_color").text
        availability = item.find("p", class_="instock availability").text.strip()
        rating_tag = item.find("p", class_="star-rating")
        rating_class = rating_tag["class"] if rating_tag else []
        rating = rating_class[1] if len(rating_class) > 1 else "No rating"

        products.append({
            "Title": title,
            "Price": price,
            "Availability": availability,
            "Rating": rating
        })

    return products


def main():
    all_products = []

    for page in range(1, 6):  # Scrape first 5 pages
        print(f"Scraping page {page}...")
        products = scrape_page(page)
        all_products.extend(products)
        time.sleep(1)  # polite delay

    import os
    os.makedirs("output", exist_ok=True)
    df = pd.DataFrame(all_products)
    df.to_csv("output/products.csv", index=False)
    print("Scraping complete. Data saved to output/products.csv")


if __name__ == "__main__":
    main()