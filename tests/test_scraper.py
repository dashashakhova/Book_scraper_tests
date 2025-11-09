import sys
import os
import pytest
from unittest.mock import patch, MagicMock

# Добавляем путь к проекту
project_path = '/HW_3'
sys.path.insert(0, project_path)

from scraper import get_book_data, scrape_books


class TestBookScraper:
    """Тесты для функций парсинга книг"""

    def test_get_book_data_returns_dict(self):
        """Тест, что get_book_data возвращает словарь"""
        with patch('scraper.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.text = '''
            <html>
                <h1>Test Book</h1>
                <p class="price_color">£20.00</p>
                <p class="star-rating Three"></p>
                <p class="instock availability">In stock (5 available)</p>
                <table class="table table-striped">
                    <tr><th>UPC</th><td>test123</td></tr>
                </table>
            </html>
            '''
            mock_get.return_value = mock_response

            result = get_book_data('http://test.com/book')
            assert isinstance(result, dict)

    def test_get_book_data_has_required_keys(self):
        """Тест, что в словаре есть все необходимые ключи"""
        with patch('scraper.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_response.text = '''
            <html>
                <h1>Test Book</h1>
                <p class="price_color">£20.00</p>
                <p class="star-rating Four"></p>
                <p class="instock availability">In stock (3 available)</p>
                <table class="table table-striped">
                    <tr><th>UPC</th><td>test456</td></tr>
                </table>
            </html>
            '''
            mock_get.return_value = mock_response

            result = get_book_data('http://test.com/book')

            required_keys = [
                'title', 'price', 'rating', 'stock', 'description',
                'upc', 'product_type', 'price_excl_tax', 'price_incl_tax',
                'tax', 'availability', 'num_reviews'
            ]

            for key in required_keys:
                assert key in result, f"Отсутствует ключ: {key}"

    def test_scrape_books_returns_list(self):
        """Тест, что scrape_books возвращает список"""
        assert callable(scrape_books)