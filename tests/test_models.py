from src.models import Employer, Salary, Vacancy


class TestEmployerModel:
    """Тесты для модели Employer"""

    def test_employer_creation(self):
        """Тест создания работодателя"""
        employer = Employer(
            id=123,
            name="Test Company",
            url="https://test.com",
            alternate_url="https://hh.ru/employer/123",
            description="Test description",
        )

        assert employer.id == 123
        assert employer.name == "Test Company"
        assert employer.url == "https://test.com"
        assert employer.alternate_url == "https://hh.ru/employer/123"
        assert employer.description == "Test description"

    def test_employer_from_dict(self):
        """Тест создания из словаря API"""
        api_data = {
            "id": 456,
            "name": "API Company",
            "site_url": "https://api-company.com",
            "alternate_url": "https://hh.ru/employer/456",
            "description": "API description",
        }

        employer = Employer.from_dict(api_data)

        assert employer.id == 456
        assert employer.name == "API Company"
        assert employer.url == "https://api-company.com"
        assert employer.alternate_url == "https://hh.ru/employer/456"
        assert employer.description == "API description"


class TestSalaryModel:
    """Тесты для модели Salary"""

    def test_salary_creation(self):
        """Тест создания зарплаты"""
        salary = Salary(from_=100000, to=150000, currency="RUR", gross=True)

        assert salary.from_ == 100000
        assert salary.to == 150000
        assert salary.currency == "RUR"
        assert salary.gross is True

    def test_salary_from_dict(self):
        """Тест создания из словаря API"""
        api_data = {"from": 80000, "to": 120000, "currency": "EUR", "gross": False}

        salary = Salary.from_dict(api_data)

        assert salary.from_ == 80000
        assert salary.to == 120000
        assert salary.currency == "EUR"
        assert salary.gross is False

    def test_salary_average(self):
        """Тест расчета средней зарплаты"""
        # Обе границы указаны
        salary1 = Salary(from_=100000, to=150000)
        assert salary1.average == 125000

        # Только from
        salary2 = Salary(from_=100000)
        assert salary2.average == 100000

        # Только to
        salary3 = Salary(to=150000)
        assert salary3.average == 150000

        # Нет данных
        salary4 = Salary()
        assert salary4.average is None


class TestVacancyModel:
    """Тесты для модели Vacancy"""

    def test_vacancy_creation(self):
        """Тест создания вакансии"""
        salary = Salary(from_=100000, to=150000, currency="RUR")

        vacancy = Vacancy(
            id=789,
            name="Test Vacancy",
            employer_id=123,
            salary=salary,
            url="https://test-vacancy.com",
            alternate_url="https://hh.ru/vacancy/789",
            snippet_requirement="Требования",
            snippet_responsibility="Обязанности",
            experience="1-3 года",
            employment="полная занятость",
        )

        assert vacancy.id == 789
        assert vacancy.name == "Test Vacancy"
        assert vacancy.employer_id == 123
        assert vacancy.salary == salary
        assert vacancy.url == "https://test-vacancy.com"
        assert vacancy.alternate_url == "https://hh.ru/vacancy/789"
        assert vacancy.snippet_requirement == "Требования"
        assert vacancy.snippet_responsibility == "Обязанности"
        assert vacancy.experience == "1-3 года"
        assert vacancy.employment == "полная занятость"

    def test_vacancy_from_dict(self):
        """Тест создания из словаря API"""
        api_data = {
            "id": 999,
            "name": "API Vacancy",
            "employer": {"id": 456},
            "salary": {"from": 80000, "to": 120000, "currency": "USD"},
            "url": "https://api-vacancy.com",
            "alternate_url": "https://hh.ru/vacancy/999",
            "snippet": {"requirement": "API требования", "responsibility": "API обязанности"},
            "experience": {"name": "3-6 лет"},
            "employment": {"name": "удаленная работа"},
        }

        vacancy = Vacancy.from_dict(api_data)

        assert vacancy.id == 999
        assert vacancy.name == "API Vacancy"
        assert vacancy.employer_id == 456
        assert vacancy.salary.from_ == 80000
        assert vacancy.salary.to == 120000
        assert vacancy.salary.currency == "USD"
        assert vacancy.url == "https://api-vacancy.com"
        assert vacancy.alternate_url == "https://hh.ru/vacancy/999"
        assert vacancy.snippet_requirement == "API требования"
        assert vacancy.snippet_responsibility == "API обязанности"
        assert vacancy.experience == "3-6 лет"
        assert vacancy.employment == "удаленная работа"

    def test_employer_default_values(self):
        """Тест значений по умолчанию для Employer"""
        employer = Employer(id=1, name="Test")

        assert employer.id == 1
        assert employer.name == "Test"
        assert employer.url is None
        assert employer.alternate_url is None
        assert employer.description is None

    def test_salary_default_values(self):
        """Тест значений по умолчанию для Salary"""
        salary = Salary()

        assert salary.from_ is None
        assert salary.to is None
        assert salary.currency is None
        assert salary.gross is None

    def test_vacancy_default_values(self):
        """Тест значений по умолчанию для Vacancy"""
        vacancy = Vacancy(id=1, name="Test", employer_id=123)

        assert vacancy.id == 1
        assert vacancy.name == "Test"
        assert vacancy.employer_id == 123
        assert vacancy.salary is None
        assert vacancy.url is None
        assert vacancy.alternate_url is None
        assert vacancy.snippet_requirement is None
        assert vacancy.snippet_responsibility is None
        assert vacancy.experience is None
        assert vacancy.employment is None
