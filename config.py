import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

load_dotenv()


@dataclass
class DatabaseConfig:
    """Конфигурация базы данных"""

    dbname: str = os.getenv("DB_NAME", "hh_vacancies")
    user: str = os.getenv("DB_USER", "postgres")
    password: str = os.getenv("DB_PASSWORD", "")
    host: str = os.getenv("DB_HOST", "localhost")
    port: str = os.getenv("DB_PORT", "5432")


@dataclass
class APIConfig:
    """Конфигурация API"""

    base_url: str = "https://api.hh.ru"
    headers: Optional[Dict[str, str]] = None
    timeout: int = 10

    def __post_init__(self):
        if self.headers is None:
            self.headers = {"User-Agent": "HH-API-Client/1.0 (your-email@example.com)", "Accept": "application/json"}


class CompaniesConfig:
    """Список компаний для сбора данных (10 компаний как в ТЗ)"""

    COMPANIES: List[Dict[str, Any]] = [
        {"id": "15478", "name": "VK"},
        {"id": "1122462", "name": "Сбер"},
        {"id": "3529", "name": "Яндекс"},
        {"id": "1740", "name": "Альфа-Банк"},
        {"id": "3776", "name": "МТС"},
        {"id": "4181", "name": "Билайн"},
        {"id": "1057", "name": "Касперский"},
        {"id": "39305", "name": "Газпром нефть"},
        {"id": "64174", "name": "2ГИС"},
        {"id": "78638", "name": "Тинькофф"},
    ]


# Глобальные конфигурации
DB_CONFIG = DatabaseConfig()
API_CONFIG = APIConfig()
COMPANIES = CompaniesConfig().COMPANIES
