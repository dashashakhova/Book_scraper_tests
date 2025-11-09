import requests
from bs4 import BeautifulSoup
import re
import time
import os

def get_book_data(book_url: str) -> dict:
    """
    Получает данные о книге с указанной страницы.
    """
    try:
        response = requests.get(book_url)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'html.parser')

        # Извлекаем название
        title = soup.find('h1').text if soup.find('h1') else "No title"

        # Извлекаем цену
        price_element = soup.find('p', class_='price_color')
        price = price_element.text if price_element else "No price"

        # Извлекаем рейтинг
        rating_element = soup.find('p', class_='star-rating')
        rating = 0
        if rating_element:
            rating_classes = rating_element.get('class', [])
            rating_map = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}
            for class_name in rating_classes:
                if class_name in rating_map:
                    rating = rating_map[class_name]
                    break

        # Извлекаем количество в наличии
        stock = 0
        availability = soup.find('p', class_='instock availability')
        if availability:
            stock_text = availability.text.strip()
            stock_match = re.search(r'\((\d+) available\)', stock_text)
            stock = int(stock_match.group(1)) if stock_match else 0

        # Извлекаем описание
        description = ""
        description_section = soup.find('div', id='product_description')
        if description_section:
            description_para = description_section.find_next_sibling('p')
            if description_para:
                description = description_para.text.strip()

        # Извлекаем данные из таблицы
        product_info = {}
        table = soup.find('table', class_='table table-striped')
        if table:
            for row in table.find_all('tr'):
                header = row.find('th')
                value = row.find('td')
                if header and value:
                    product_info[header.text.strip()] = value.text.strip()

        return {
            'title': title.strip(),
            'price': price.strip(),
            'rating': rating,
            'stock': stock,
            'description': description,
            'upc': product_info.get('UPC', ''),
            'product_type': product_info.get('Product Type', ''),
            'price_excl_tax': product_info.get('Price (excl. tax)', ''),
            'price_incl_tax': product_info.get('Price (incl. tax)', ''),
            'tax': product_info.get('Tax', ''),
            'availability': product_info.get('Availability', ''),
            'num_reviews': product_info.get('Number of reviews', '')
        }

    except Exception as e:
        print(f"Ошибка при парсинге {book_url}: {e}")
        return {}

def scrape_books(save_to_file: bool = False) -> list:
    """
    Парсит данные обо всех книгах из каталога Books to Scrape.
    """
    base_url = "http://books.toscrape.com/catalogue/"
    all_books_data = []
    page_number = 1

    try:
        while True:
            # Формируем URL страницы каталога
            if page_number == 1:
                page_url = f"{base_url}index.html"
            else:
                page_url = f"{base_url}page-{page_number}.html"

            response = requests.get(page_url)
            if response.status_code != 200:
                break

            soup = BeautifulSoup(response.text, 'html.parser')
            books = soup.find_all('article', class_='product_pod')

            if not books:
                break

            for book in books:
                book_link = book.find('h3').find('a')['href']
                if book_link.startswith('../../../'):
                    book_link = book_link.replace('../../../', '')
                    book_url = f"http://books.toscrape.com/catalogue/{book_link}"
                else:
                    book_url = f"{base_url}{book_link}"

                book_data = get_book_data(book_url)
                if book_data:
                    all_books_data.append(book_data)

                time.sleep(0.1)  # Задержка чтобы не перегружать сервер

            next_button = soup.find('li', class_='next')
            if not next_button:
                break

            page_number += 1

    except Exception as e:
        print(f"Ошибка при парсинге каталога: {e}")

    # Сохраняем в файл если требуется
    if save_to_file and all_books_data:
        save_books_to_file(all_books_data)

    return all_books_data

def save_books_to_file(books_data: list, filename: str = "artifacts/books_data.txt") -> None:
    """
    Сохраняет данные о книгах в текстовый файл.
    """
    try:
        with open(filename, 'w', encoding='utf-8') as file:
            file.write(f"Данные обновлены: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            file.write(f"Всего книг: {len(books_data)}\n")
            file.write("=" * 60 + "\n\n")

            for i, book in enumerate(books_data, 1):
                file.write(f"Книга #{i}\n")
                file.write(f"Название: {book.get('title', 'N/A')}\n")
                file.write(f"Цена: {book.get('price', 'N/A')}\n")
                file.write(f"Рейтинг: {book.get('rating', 'N/A')}/5\n")
                file.write(f"В наличии: {book.get('stock', 'N/A')} шт.\n")
                file.write(f"Описание: {book.get('description', 'N/A')}\n")
                file.write(f"UPC: {book.get('upc', 'N/A')}\n")
                file.write(f"Тип продукта: {book.get('product_type', 'N/A')}\n")
                file.write(f"Цена без налога: {book.get('price_excl_tax', 'N/A')}\n")
                file.write(f"Цена с налогом: {book.get('price_incl_tax', 'N/A')}\n")
                file.write(f"Налог: {book.get('tax', 'N/A')}\n")
                file.write(f"Доступность: {book.get('availability', 'N/A')}\n")
                file.write(f"Количество отзывов: {book.get('num_reviews', 'N/A')}\n")
                file.write("-" * 50 + "\n\n")

        print(f"Данные сохранены в файл: {filename}")

    except Exception as e:
        print(f"Ошибка при сохранении в файл: {e}")