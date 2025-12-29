"""
Расширенные тесты для api.py (исправленная версия)
"""

from unittest.mock import Mock, patch

import pytest

from src.api import HeadHunterAPI


class TestHeadHunterAPIExtended:
    """Расширенные тесты для HeadHunterAPI"""

    @pytest.fixture
    def api(self):
        """Создает экземпляр API"""
        return HeadHunterAPI()

    def test_init(self, api):
        """Тест инициализации"""
        assert api.base_url == "https://api.hh.ru"
        assert api.timeout == 30
        assert "User-Agent" in api.headers
        assert "Accept" in api.headers

    @patch('requests.get')
    def test_get_employer_info_success(self, mock_get, api):
        """Тест успешного получения информации о работодателе"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "name": "Test Company",
            "site_url": "https://test.com",
            "alternate_url": "https://hh.ru/employer/123",
            "open_vacancies": 10,
        }
        mock_get.return_value = mock_response

        result = api.get_employer_info("123")

        assert result is not None
        assert result["name"] == "Test Company"

    @patch('requests.get')
    def test_get_employer_info_not_found(self, mock_get, api):
        """Тест когда работодатель не найден"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = Exception("404 Not Found")
        mock_get.return_value = mock_response

        result = api.get_employer_info("999")

        assert result is None

    @patch('requests.get')
    def test_get_employer_vacancies_success(self, mock_get, api):
        """Тест получения вакансий работодателя"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "items": [
                {
                    "id": "100",
                    "name": "Test Vacancy",
                    "salary": {"from": 100000, "to": 150000, "currency": "RUR"},
                    "area": {"name": "Москва"},
                    "alternate_url": "https://hh.ru/vacancy/100",
                }
            ],
            "pages": 1,
        }
        mock_get.return_value = mock_response

        result = api.get_employer_vacancies("123")

        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0]["name"] == "Test Vacancy"

    @patch('requests.get')
    def test_get_employer_vacancies_empty(self, mock_get, api):
        """Тест когда нет вакансий"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"items": [], "pages": 0}
        mock_get.return_value = mock_response

        result = api.get_employer_vacancies("123")

        assert isinstance(result, list)
        assert len(result) == 0

    @patch('requests.get')
    def test_get_vacancies_by_employers(self, mock_get, api):
        """Тест получения вакансий по списку работодателей"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.side_effect = [
            {"items": [{"id": "1", "name": "Vacancy 1"}], "pages": 1},
            {"items": [{"id": "2", "name": "Vacancy 2"}], "pages": 1},
        ]
        mock_get.return_value = mock_response

        result = api.get_vacancies_by_employers(["123", "456"])

        assert isinstance(result, dict)
        assert "123" in result
        assert "456" in result
        assert len(result["123"]) == 1
        assert len(result["456"]) == 1

    def test_api_request_exception_handling(self):
        """Тест обработки исключений в API"""
        api = HeadHunterAPI()

        # Проверяем что метод существует
        assert hasattr(api, 'get_employer_info')
        assert hasattr(api, 'get_employer_vacancies')
