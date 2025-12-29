from typing import Any
from unittest.mock import MagicMock, Mock, patch

import pytest

from src.database import DBCreator, DBManager


class TestDBCreatorExtended:
    """Расширенные тесты для DBCreator"""

    def test_create_database_success(self, monkeypatch: Any) -> None:
        """Тест успешного создания БД"""
        creator = DBCreator("test_db", "user", "pass", "localhost", "5432")

        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.fetchone.return_value = None  # БД не существует

        monkeypatch.setattr('psycopg2.connect', Mock(return_value=mock_conn))

        creator.create_database()

        # Проверяем что были вызовы
        assert mock_cursor.execute.call_count >= 1

    def test_create_database_exists(self, monkeypatch: Any) -> None:
        """Тест когда БД уже существует"""
        creator = DBCreator("test_db", "user", "pass", "localhost", "5432")

        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.fetchone.return_value = [1]  # БД существует

        monkeypatch.setattr('psycopg2.connect', Mock(return_value=mock_conn))

        creator.create_database()

    def test_create_tables_success(self, monkeypatch: Any) -> None:
        """Тест создания таблиц"""
        creator = DBCreator("test_db", "user", "pass", "localhost", "5432")

        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor

        monkeypatch.setattr('psycopg2.connect', Mock(return_value=mock_conn))

        creator.create_tables()

        # Проверяем что были вызовы CREATE TABLE
        assert mock_cursor.execute.call_count >= 2


class TestDBManagerExtended:
    """Расширенные тесты для DBManager"""

    @pytest.fixture
    def mock_db_manager(self) -> Any:
        """Создает DBManager с мокнутым соединением"""
        manager = DBManager("test_db", "user", "pass", "localhost", "5432")

        # Создаем MagicMock вместо Mock для поддержки контекстного менеджера
        mock_conn = MagicMock()
        mock_cursor = MagicMock()

        # Настраиваем поведение для контекстного менеджера
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
        mock_conn.cursor.return_value.__exit__.return_value = None

        # Мокаем реальное соединение
        manager.connection = mock_conn

        return manager, mock_conn, mock_cursor

    def test_connect_success(self, monkeypatch: Any) -> None:
        """Тест успешного подключения"""
        manager = DBManager("test_db", "user", "pass", "localhost", "5432")

        mock_conn = Mock()
        mock_conn.closed = False

        monkeypatch.setattr('psycopg2.connect', Mock(return_value=mock_conn))

        manager._connect()

        assert manager.connection == mock_conn

    def test_close(self) -> None:
        """Тест закрытия соединения"""
        manager = DBManager("test_db", "user", "pass", "localhost", "5432")

        mock_conn = Mock()
        mock_conn.closed = False
        manager.connection = mock_conn

        manager.close()

        assert mock_conn.close.called

    @patch('src.database.DBManager._connect')
    def test_insert_employer_success(self, mock_connect: Any) -> None:
        """Тест успешной вставки работодателя"""
        manager = DBManager("test_db", "user", "pass", "localhost", "5432")

        # Создаем моки
        mock_conn = MagicMock()
        mock_cursor = MagicMock()

        # Настраиваем поведение
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
        mock_conn.cursor.return_value.__exit__.return_value = None

        manager.connection = mock_conn
        mock_connect.return_value = None  # _connect не должен вызываться

        result = manager.insert_employer(
            employer_id=1,
            name="Test Company",
            url="http://test.com",
            alternate_url="http://hh.ru/employer/1",
            open_vacancies=5,
        )

        assert result is True

    @patch('src.database.DBManager._connect')
    def test_insert_vacancy_success(self, mock_connect: Any) -> None:
        """Тест успешной вставки вакансии"""
        manager = DBManager("test_db", "user", "pass", "localhost", "5432")

        # Создаем моки
        mock_conn = MagicMock()
        mock_cursor = MagicMock()

        # Настраиваем поведение
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
        mock_conn.cursor.return_value.__exit__.return_value = None

        manager.connection = mock_conn
        mock_connect.return_value = None

        result = manager.insert_vacancy(
            vacancy_id=100,
            employer_id=1,
            name="Test Vacancy",
            salary_from=100000,
            salary_to=150000,
            salary_currency="RUR",
            area="Москва",
            url="http://hh.ru/vacancy/100",
        )

        assert result is True

    @patch('src.database.DBManager._connect')
    def test_get_avg_salary_with_data(self, mock_connect: Any) -> None:
        """Тест расчета средней зарплаты с данными"""
        manager = DBManager("test_db", "user", "pass", "localhost", "5432")

        # Создаем моки
        mock_conn = MagicMock()
        mock_cursor = MagicMock()

        # Настраиваем поведение
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
        mock_conn.cursor.return_value.__exit__.return_value = None
        mock_cursor.fetchone.return_value = [125000.50]

        manager.connection = mock_conn
        mock_connect.return_value = None

        result = manager.get_avg_salary()

        assert result == 125000.50

    def test_get_avg_salary_no_data(self) -> None:
        """Тест расчета средней зарплаты без данных"""
        manager = DBManager("test_db", "user", "pass", "localhost", "5432")

        # Создаем мок connection
        mock_conn = MagicMock()
        mock_cursor = MagicMock()

        # Настраиваем поведение
        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
        mock_conn.cursor.return_value.__exit__.return_value = None
        mock_cursor.fetchone.return_value = [None]

        # Подставляем мок connection
        manager.connection = mock_conn

        # Мокаем _connect чтобы он не перезаписывал наш connection
        with patch.object(manager, '_connect'):
            result = manager.get_avg_salary()
            assert result == 0.0

    @patch('src.database.DBManager._connect')
    def test_get_vacancies_with_keyword_empty(self, mock_connect: Any) -> None:
        """Тест поиска по ключевому слову (нет результатов)"""
        manager = DBManager("test_db", "user", "pass", "localhost", "5432")

        mock_conn = MagicMock()
        mock_cursor = MagicMock()

        mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
        mock_conn.cursor.return_value.__exit__.return_value = None
        mock_cursor.fetchall.return_value = []

        manager.connection = mock_conn
        mock_connect.return_value = None

        result = manager.get_vacancies_with_keyword("nonexistent")

        assert result == []

    def test_context_manager(self, monkeypatch: Any) -> None:
        """Тест работы контекстного менеджера (with)"""
        mock_conn = Mock()
        mock_conn.closed = False

        monkeypatch.setattr('psycopg2.connect', Mock(return_value=mock_conn))

        with DBManager("test_db", "user", "pass", "localhost", "5432") as manager:
            assert manager.connection == mock_conn

        assert mock_conn.close.called

    def test_methods_exist(self) -> None:
        """Тест что все методы DBManager существуют"""
        manager = DBManager("test_db", "user", "pass", "localhost", "5432")

        required_methods = [
            'get_companies_and_vacancies_count',
            'get_all_vacancies',
            'get_avg_salary',
            'get_vacancies_with_higher_salary',
            'get_vacancies_with_keyword',
            'insert_employer',
            'insert_vacancy',
            '_connect',
            'close',
        ]

        for method in required_methods:
            assert hasattr(manager, method), f"Метод {method} отсутствует"
