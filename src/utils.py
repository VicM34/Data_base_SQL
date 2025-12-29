import re
from typing import Any, Dict, Optional


def clean_text(text: Optional[str]) -> Optional[str]:
    """
    Очищает текст от HTML тегов и лишних пробелов

    Args:
        text: Исходный текст, может содержать HTML теги

    Returns:
        Очищенный текст или None если вход был None

    Examples:
        >>> clean_text("<p>Текст с <b>тегами</b></p>")
        'Текст с тегами'
        >>> clean_text("Много     пробелов")
        'Много пробелов'
        >>> clean_text(None) is None
        True
        >>> clean_text("")
        ''
    """
    if text is None:
        return None

    # Удаляем HTML теги
    text = re.sub(r'<[^>]+>', '', text)

    # Заменяем несколько пробелов на один
    text = re.sub(r'\s+', ' ', text)

    # Обрезаем пробелы по краям
    return text.strip()


def parse_salary(salary_data: Optional[Dict[str, Any]]) -> tuple:
    """
    Парсит данные о зарплате из API hh.ru

    Args:
        salary_data: Словарь с данными о зарплате от API

    Returns:
        tuple: (salary_from, salary_to, currency)

    Examples:
        >>> parse_salary({"from": 100000, "to": 150000, "currency": "RUR"})
        (100000, 150000, 'RUR')
        >>> parse_salary({"from": 100000, "currency": "EUR"})
        (100000, None, 'EUR')
        >>> parse_salary(None)
        (None, None, None)
    """
    if not salary_data:
        return None, None, None

    salary_from = salary_data.get("from")
    salary_to = salary_data.get("to")
    currency = salary_data.get("currency")

    return salary_from, salary_to, currency


def format_salary(salary_from: Optional[int], salary_to: Optional[int], currency: Optional[str]) -> str:
    """
    Форматирует зарплату для отображения пользователю

    Args:
        salary_from: Нижняя граница зарплаты
        salary_to: Верхняя граница зарплаты
        currency: Валюта зарплаты

    Returns:
        Отформатированная строка с зарплатой

    Examples:
        >>> format_salary(100000, 150000, "RUR")
        '100000 - 150000 RUR'
        >>> format_salary(100000, None, "EUR")
        'от 100000 EUR'
        >>> format_salary(None, None, None)
        'Не указана'
        >>> format_salary(100000, 150000, None)
        '100000 - 150000'
    """
    if salary_from is None and salary_to is None:
        return "Не указана"

    # Форматируем с учетом возможного None в currency
    currency_part = f" {currency}" if currency else ""

    if salary_from is not None and salary_to is not None:
        return f"{salary_from} - {salary_to}{currency_part}"
    elif salary_from is not None:
        return f"от {salary_from}{currency_part}"
    elif salary_to is not None:
        return f"до {salary_to}{currency_part}"

    return "Не указана"
