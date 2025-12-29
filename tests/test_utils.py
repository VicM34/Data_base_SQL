from src.utils import clean_text, format_salary, parse_salary


class TestCleanText:
    """Тесты для функции clean_text"""

    def test_clean_text_html(self):
        """Тест очистки HTML тегов"""
        html_text = "<p>Это <b>жирный</b> текст</p>"
        result = clean_text(html_text)
        assert result == "Это жирный текст"

    def test_clean_text_multiple_spaces(self):
        """Тест удаления лишних пробелов"""
        text = "Много     пробелов    здесь"
        result = clean_text(text)
        assert result == "Много пробелов здесь"

    def test_clean_text_trim(self):
        """Тест обрезки пробелов по краям"""
        text = "   текст с пробелами   "
        result = clean_text(text)
        assert result == "текст с пробелами"

    def test_clean_text_none(self):
        """Тест с None входом"""
        result = clean_text(None)
        assert result is None

    def test_clean_text_empty(self):
        """Тест с пустой строкой"""
        result = clean_text("")
        assert result == ""

    def test_clean_text_mixed(self):
        """Тест с комбинированным текстом"""
        text = "   <div>Текст  с   <span>тегами</span>  </div>   "
        result = clean_text(text)
        assert result == "Текст с тегами"


class TestParseSalary:
    """Тесты для функции parse_salary"""

    def test_parse_salary_full(self):
        """Тест парсинга полной зарплаты"""
        salary_data = {"from": 100000, "to": 150000, "currency": "RUR", "gross": True}

        from_val, to_val, currency = parse_salary(salary_data)

        assert from_val == 100000
        assert to_val == 150000
        assert currency == "RUR"

    def test_parse_salary_only_from(self):
        """Тест парсинга зарплаты только от"""
        salary_data = {"from": 100000, "currency": "EUR"}

        from_val, to_val, currency = parse_salary(salary_data)

        assert from_val == 100000
        assert to_val is None
        assert currency == "EUR"

    def test_parse_salary_only_to(self):
        """Тест парсинга зарплаты только до"""
        salary_data = {"to": 150000, "currency": "USD"}

        from_val, to_val, currency = parse_salary(salary_data)

        assert from_val is None
        assert to_val == 150000
        assert currency == "USD"

    def test_parse_salary_none(self):
        """Тест парсинга None зарплаты"""
        from_val, to_val, currency = parse_salary(None)

        assert from_val is None
        assert to_val is None
        assert currency is None

    def test_parse_salary_empty(self):
        """Тест парсинга пустой зарплаты"""
        salary_data = {}
        from_val, to_val, currency = parse_salary(salary_data)

        assert from_val is None
        assert to_val is None
        assert currency is None

    def test_parse_salary_with_gross_only(self):
        """Тест парсинга зарплаты только с gross"""
        salary_data = {"gross": True}

        from_val, to_val, currency = parse_salary(salary_data)

        assert from_val is None
        assert to_val is None
        assert currency is None


class TestFormatSalary:
    """Тесты для функции format_salary"""

    def test_format_salary_full(self):
        """Тест форматирования полной зарплаты"""
        result = format_salary(100000, 150000, "RUR")
        assert result == "100000 - 150000 RUR"

    def test_format_salary_only_from(self):
        """Тест форматирования зарплаты только от"""
        result = format_salary(100000, None, "EUR")
        assert result == "от 100000 EUR"

    def test_format_salary_only_to(self):
        """Тест форматирования зарплаты только до"""
        result = format_salary(None, 150000, "USD")
        assert result == "до 150000 USD"

    def test_format_salary_none(self):
        """Тест форматирования без зарплаты"""
        result = format_salary(None, None, None)
        assert result == "Не указана"

    def test_format_salary_no_currency(self):
        """Тест форматирования без валюты"""
        result = format_salary(100000, 150000, None)
        assert result == "100000 - 150000"

    def test_format_salary_currency_empty_string(self):
        """Тест форматирования с пустой строкой валюты"""
        result = format_salary(100000, 150000, "")
        assert result == "100000 - 150000"

    def test_format_salary_from_without_currency(self):
        """Тест форматирования 'от' без валюты"""
        result = format_salary(100000, None, None)
        assert result == "от 100000"

    def test_format_salary_to_without_currency(self):
        """Тест форматирования 'до' без валюты"""
        result = format_salary(None, 150000, None)
        assert result == "до 150000"


if __name__ == "__main__":
    # Быстрая проверка работы функций
    print("Быстрая проверка utils.py:")
    # Проверка clean_text
    test_html = "<p>Тест <b>текста</b></p>"
    cleaned = clean_text(test_html)
    print(f"clean_text('{test_html}') = '{cleaned}'")
    # Проверка parse_salary
    salary_data = {"from": 100000, "to": 150000, "currency": "RUR"}
    parsed = parse_salary(salary_data)
    print(f"parse_salary({salary_data}) = {parsed}")
    # Проверка format_salary
    formatted = format_salary(100000, 150000, "RUR")
    print(f"format_salary(100000, 150000, 'RUR') = '{formatted}'")
