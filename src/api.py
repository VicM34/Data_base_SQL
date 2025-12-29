"""
Класс для работы с API hh.ru
"""

import time
from typing import Any, Dict, List, Optional

import requests


class HeadHunterAPI:
    """Класс для работы с API hh.ru"""

    def __init__(self) -> None:
        self.base_url = "https://api.hh.ru"
        self.headers = {"User-Agent": "HH-API-Client/1.0", "Accept": "application/json"}
        self.timeout = 30

    def get_employer_info(self, employer_id: str) -> Optional[Dict[str, Any]]:
        """
        Получает информацию о работодателе

        Args:
            employer_id: ID работодателя на hh.ru

        Returns:
            Словарь с информацией о работодателе или None
        """
        url = f"{self.base_url}/employers/{employer_id}"

        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Ошибка получения данных работодателя {employer_id}: {e}")
            return None

    def get_employer_vacancies(self, employer_id: str, per_page: int = 50) -> List[Dict[str, Any]]:
        """
        Получает вакансии работодателя

        Args:
            employer_id: ID работодателя
            per_page: количество вакансий на странице

        Returns:
            Список вакансий
        """
        all_vacancies = []
        page = 0
        pages = 1

        while page < pages:
            params = {"employer_id": employer_id, "per_page": per_page, "page": page}

            url = f"{self.base_url}/vacancies"

            try:
                response = requests.get(url, headers=self.headers, params=params, timeout=self.timeout)
                response.raise_for_status()
                data = response.json()

                all_vacancies.extend(data.get("items", []))

                page += 1
                pages = data.get("pages", 1)

                # Ограничение API hh.ru
                time.sleep(0.2)

            except Exception as e:
                print(f"Ошибка получения вакансий страницы {page}: {e}")
                break

        return all_vacancies

    def get_vacancies_by_employers(self, employer_ids: List[str]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Получает вакансии для списка работодателей

        Args:
            employer_ids: список ID работодателей

        Returns:
            Словарь {employer_id: список вакансий}
        """
        result = {}

        for employer_id in employer_ids:
            print(f"Получение вакансий для работодателя {employer_id}...")
            vacancies = self.get_employer_vacancies(employer_id)
            result[employer_id] = vacancies
            print(f"  Найдено {len(vacancies)} вакансий")

            # Пауза между запросами к разным работодателям
            time.sleep(1)

        return result
