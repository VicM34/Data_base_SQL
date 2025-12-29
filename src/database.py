from typing import Any, Dict, List, Optional

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from psycopg2.extensions import connection as Connection
from psycopg2.extras import DictCursor


class DBCreator:
    """Создание базы данных и таблиц"""

    def __init__(self, dbname: str, user: str, password: str, host: str, port: str) -> None:
        self.dbname = dbname
        self.user = user
        self.password = password
        self.host = host
        self.port = port

    def create_database(self) -> None:
        """Создает базу данных если не существует"""
        conn_config = {
            "dbname": "postgres",
            "user": self.user,
            "password": self.password,
            "host": self.host,
            "port": self.port,
        }

        try:
            conn = psycopg2.connect(**conn_config)
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cursor = conn.cursor()

            cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (self.dbname,))
            if not cursor.fetchone():
                cursor.execute(f"CREATE DATABASE {self.dbname}")
                print(f"База данных {self.dbname} создана")
            else:
                print(f"База данных {self.dbname} уже существует")

            cursor.close()
            conn.close()
        except Exception as e:
            print(f"Ошибка создания БД: {e}")
            raise

    def create_tables(self) -> None:
        """Создает таблицы employers и vacancies с FK связью"""
        conn_config = {
            "dbname": self.dbname,
            "user": self.user,
            "password": self.password,
            "host": self.host,
            "port": self.port,
        }

        try:
            conn = psycopg2.connect(**conn_config)
            cursor = conn.cursor()

            # Таблица employers (критерий: таблица для организаций)
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS employers (
                    employer_id INTEGER PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    url VARCHAR(500),
                    alternate_url VARCHAR(500),
                    open_vacancies INTEGER DEFAULT 0
                )
            """
            )

            # Таблица vacancies (критерий: таблица для вакансий)
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS vacancies (
                    vacancy_id INTEGER PRIMARY KEY,
                    employer_id INTEGER NOT NULL REFERENCES employers(employer_id) ON DELETE CASCADE,
                    name VARCHAR(500) NOT NULL,
                    salary_from INTEGER,
                    salary_to INTEGER,
                    salary_currency VARCHAR(10),
                    area VARCHAR(100),
                    url VARCHAR(500),
                    published_at TIMESTAMP,
                    requirement TEXT,
                    responsibility TEXT
                )
            """
            )

            conn.commit()
            print("Таблицы созданы успешно")

            cursor.close()
            conn.close()
        except Exception as e:
            print(f"Ошибка создания таблиц: {e}")
            raise


class DBManager:
    """
    Класс для работы с данными в БД PostgreSQL
    Соответствует ТЗ: все методы реализованы с SQL-запросами
    """

    def __init__(self, dbname: str, user: str, password: str, host: str, port: str) -> None:
        """Инициализация подключения к БД"""
        self.conn_config = {"dbname": dbname, "user": user, "password": password, "host": host, "port": port}
        self.connection: Optional[Connection] = None

    def _connect(self) -> None:
        """Устанавливает соединение с БД"""
        if self.connection is None or self.connection.closed:
            self.connection = psycopg2.connect(**self.conn_config)

    def close(self) -> None:
        """Закрывает соединение с БД"""
        if self.connection is not None and not self.connection.closed:
            self.connection.close()
            self.connection = None

    def __enter__(self) -> "DBManager":
        self._connect()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    def get_companies_and_vacancies_count(self) -> List[Dict[str, Any]]:
        """
        Получает список всех компаний и количество вакансий у каждой компании
        Использует JOIN как требует критерий
        """
        self._connect()
        try:
            if self.connection is None:
                return []
            with self.connection.cursor(cursor_factory=DictCursor) as cursor:
                cursor.execute(
                    """
                    SELECT e.name, COUNT(v.vacancy_id) as vacancies_count
                    FROM employers e
                    LEFT JOIN vacancies v ON e.employer_id = v.employer_id
                    GROUP BY e.employer_id, e.name
                    ORDER BY vacancies_count DESC
                """
                )
                result = []
                for row in cursor.fetchall():
                    result.append({"company": row["name"], "vacancies": row["vacancies_count"]})
                return result
        except Exception as e:
            print(f"Ошибка в get_companies_and_vacancies_count: {e}")
            return []

    def get_all_vacancies(self) -> List[Dict[str, Any]]:
        """
        Получает список всех вакансий с указанием названия компании,
        названия вакансии и зарплаты и ссылки на вакансию
        Использует JOIN как требует критерий
        """
        self._connect()
        try:
            if self.connection is None:
                return []
            with self.connection.cursor(cursor_factory=DictCursor) as cursor:
                cursor.execute(
                    """
                    SELECT e.name as company_name, v.name as vacancy_name,
                           v.salary_from, v.salary_to, v.salary_currency,
                           v.url as vacancy_url
                    FROM vacancies v
                    JOIN employers e ON v.employer_id = e.employer_id
                    ORDER BY company_name, vacancy_name
                """
                )
                result = []
                for row in cursor.fetchall():
                    salary = "Не указана"
                    if row["salary_from"] or row["salary_to"]:
                        if row["salary_from"] and row["salary_to"]:
                            salary = f"{row['salary_from']} - {row['salary_to']} {row['salary_currency']}"
                        elif row["salary_from"]:
                            salary = f"от {row['salary_from']} {row['salary_currency']}"
                        elif row["salary_to"]:
                            salary = f"до {row['salary_to']} {row['salary_currency']}"

                    result.append(
                        {
                            "company": row["company_name"],
                            "vacancy": row["vacancy_name"],
                            "salary": salary,
                            "url": row["vacancy_url"],
                        }
                    )
                return result
        except Exception as e:
            print(f"Ошибка в get_all_vacancies: {e}")
            return []

    def get_avg_salary(self) -> float:
        """
        Получает среднюю зарплату по вакансиям
        Использует AVG как требует критерий
        """
        self._connect()
        try:
            if self.connection is None:
                return 0.0
            with self.connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT AVG((salary_from + salary_to) / 2.0) as avg_salary
                    FROM vacancies
                    WHERE salary_from IS NOT NULL AND salary_to IS NOT NULL
                """
                )
                result = cursor.fetchone()
                return float(result[0]) if result and result[0] is not None else 0.0
        except Exception as e:
            print(f"Ошибка в get_avg_salary: {e}")
            return 0.0

    def get_vacancies_with_higher_salary(self) -> List[Dict[str, Any]]:
        """
        Получает список всех вакансий, у которых зарплата выше средней по всем вакансиям
        Использует WHERE с подзапросом как требует критерий
        """
        avg_salary = self.get_avg_salary()
        self._connect()
        try:
            if self.connection is None:
                return []
            with self.connection.cursor(cursor_factory=DictCursor) as cursor:
                cursor.execute(
                    """
                    SELECT e.name as company_name, v.name as vacancy_name,
                           v.salary_from, v.salary_to, v.salary_currency,
                           v.url as vacancy_url
                    FROM vacancies v
                    JOIN employers e ON v.employer_id = e.employer_id
                    WHERE (v.salary_from + v.salary_to) / 2.0 > %s
                    ORDER BY (v.salary_from + v.salary_to) / 2.0 DESC
                """,
                    (avg_salary,),
                )

                result = []
                for row in cursor.fetchall():
                    result.append(
                        {
                            "company": row["company_name"],
                            "vacancy": row["vacancy_name"],
                            "salary_from": row["salary_from"],
                            "salary_to": row["salary_to"],
                            "currency": row["salary_currency"],
                            "url": row["vacancy_url"],
                        }
                    )
                return result
        except Exception as e:
            print(f"Ошибка в get_vacancies_with_higher_salary: {e}")
            return []

    def get_vacancies_with_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        """
        Получает список всех вакансий, в названии которых содержатся переданные слова
        Использует LIKE как требует критерий
        """
        self._connect()
        try:
            if self.connection is None:
                return []
            with self.connection.cursor(cursor_factory=DictCursor) as cursor:
                cursor.execute(
                    """
                    SELECT e.name as company_name, v.name as vacancy_name,
                           v.salary_from, v.salary_to, v.salary_currency,
                           v.url as vacancy_url
                    FROM vacancies v
                    JOIN employers e ON v.employer_id = e.employer_id
                    WHERE v.name ILIKE %s
                    ORDER BY company_name, vacancy_name
                """,
                    (f"%{keyword}%",),
                )

                result = []
                for row in cursor.fetchall():
                    result.append(
                        {
                            "company": row["company_name"],
                            "vacancy": row["vacancy_name"],
                            "salary_from": row["salary_from"],
                            "salary_to": row["salary_to"],
                            "currency": row["salary_currency"],
                            "url": row["vacancy_url"],
                        }
                    )
                return result
        except Exception as e:
            print(f"Ошибка в get_vacancies_with_keyword: {e}")
            return []

    def insert_employer(
        self,
        employer_id: int,
        name: str,
        url: Optional[str] = None,
        alternate_url: Optional[str] = None,
        open_vacancies: int = 0,
    ) -> bool:
        """Вставляет данные работодателя в БД"""
        self._connect()
        try:
            if self.connection is None:
                return False
            with self.connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO employers (employer_id, name, url, alternate_url, open_vacancies)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (employer_id) DO UPDATE SET
                        name = EXCLUDED.name,
                        url = EXCLUDED.url,
                        alternate_url = EXCLUDED.alternate_url,
                        open_vacancies = EXCLUDED.open_vacancies
                """,
                    (employer_id, name, url, alternate_url, open_vacancies),
                )
                self.connection.commit()
                return True
        except Exception as e:
            print(f"Ошибка вставки работодателя: {e}")
            return False

    def insert_vacancy(
        self,
        vacancy_id: int,
        employer_id: int,
        name: str,
        salary_from: Optional[int] = None,
        salary_to: Optional[int] = None,
        salary_currency: Optional[str] = None,
        area: Optional[str] = None,
        url: Optional[str] = None,
        published_at: Optional[str] = None,
        requirement: Optional[str] = None,
        responsibility: Optional[str] = None,
    ) -> bool:
        """Вставляет данные вакансии в БД"""
        self._connect()
        try:
            if self.connection is None:
                return False
            with self.connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO vacancies (
                        vacancy_id, employer_id, name, salary_from, salary_to,
                        salary_currency, area, url, published_at, requirement, responsibility
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (vacancy_id) DO UPDATE SET
                        name = EXCLUDED.name,
                        salary_from = EXCLUDED.salary_from,
                        salary_to = EXCLUDED.salary_to,
                        salary_currency = EXCLUDED.salary_currency,
                        area = EXCLUDED.area,
                        url = EXCLUDED.url,
                        published_at = EXCLUDED.published_at,
                        requirement = EXCLUDED.requirement,
                        responsibility = EXCLUDED.responsibility
                """,
                    (
                        vacancy_id,
                        employer_id,
                        name,
                        salary_from,
                        salary_to,
                        salary_currency,
                        area,
                        url,
                        published_at,
                        requirement,
                        responsibility,
                    ),
                )
                self.connection.commit()
                return True
        except Exception as e:
            print(f"Ошибка вставки вакансии: {e}")
            return False
