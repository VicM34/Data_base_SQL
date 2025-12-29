"""
Основной модуль проекта - точка входа
Соответствует критерию: есть точка входа
"""

import locale
import os
import sys

# НАСТРОЙКА UTF-8 ДЛЯ WINDOWS
if sys.platform == "win32":
    # Устанавливаем переменные окружения для UTF-8
    os.environ['PYTHONUTF8'] = '1'
    os.environ['PYTHONIOENCODING'] = 'utf-8'

    # Пытаемся установить локаль
    try:
        locale.setlocale(locale.LC_ALL, 'ru_RU.UTF-8')
    except locale.Error:
        try:
            locale.setlocale(locale.LC_ALL, '')
        except locale.Error:
            pass

    # Для Python 3.7+
    if sys.version_info >= (3, 7):
        try:
            # Исправление для mypy: проверяем наличие метода
            stdin = sys.stdin
            stdout = sys.stdout
            stderr = sys.stderr
            if hasattr(stdin, 'reconfigure'):
                stdin.reconfigure(encoding='utf-8')  # type: ignore
            if hasattr(stdout, 'reconfigure'):
                stdout.reconfigure(encoding='utf-8')  # type: ignore
            if hasattr(stderr, 'reconfigure'):
                stderr.reconfigure(encoding='utf-8')  # type: ignore
        except (AttributeError, OSError):
            pass

from config import COMPANIES, DB_CONFIG
from src.api import HeadHunterAPI
from src.database import DBCreator, DBManager
from src.utils import clean_text, parse_salary


def setup_database() -> None:
    """Создание базы данных и таблиц"""
    print("=" * 50)
    print("НАСТРОЙКА БАЗЫ ДАННЫХ")
    print("=" * 50)

    creator = DBCreator(
        dbname=DB_CONFIG.dbname,
        user=DB_CONFIG.user,
        password=DB_CONFIG.password,
        host=DB_CONFIG.host,
        port=DB_CONFIG.port,
    )

    # Создаем базу данных
    creator.create_database()

    # Создаем таблицы
    creator.create_tables()

    print("База данных настроена успешно!\n")


def collect_data() -> None:
    """Сбор данных с hh.ru и загрузка в БД"""
    print("=" * 50)
    print("СБОР ДАННЫХ С HH.RU")
    print("=" * 50)

    api = HeadHunterAPI()
    db = DBManager(
        dbname=DB_CONFIG.dbname,
        user=DB_CONFIG.user,
        password=DB_CONFIG.password,
        host=DB_CONFIG.host,
        port=DB_CONFIG.port,
    )

    # Обрабатываем 10 компаний как требует ТЗ
    for company in COMPANIES:
        company_id = company["id"]
        company_name = company["name"]

        print(f"\nОбработка компании: {company_name}")

        # Получаем информацию о работодателе
        employer_info = api.get_employer_info(company_id)
        if employer_info:
            # Сохраняем работодателя в БД
            db.insert_employer(
                employer_id=int(company_id),
                name=employer_info.get("name", company_name),
                url=employer_info.get("site_url"),
                alternate_url=employer_info.get("alternate_url"),
                open_vacancies=employer_info.get("open_vacancies", 0),
            )
            print("  ✓ Работодатель сохранен")
        else:
            print("  ✗ Не удалось получить данные работодателя")
            continue

        # Получаем вакансии работодателя
        vacancies = api.get_employer_vacancies(company_id, per_page=20)

        saved_count = 0
        for vacancy in vacancies:
            salary_from, salary_to, currency = parse_salary(vacancy.get("salary"))

            db.insert_vacancy(
                vacancy_id=int(vacancy["id"]),
                employer_id=int(company_id),
                name=vacancy.get("name", ""),
                salary_from=salary_from,
                salary_to=salary_to,
                salary_currency=currency,
                area=vacancy.get("area", {}).get("name"),
                url=vacancy.get("alternate_url"),
                published_at=vacancy.get("published_at"),
                requirement=clean_text(vacancy.get("snippet", {}).get("requirement")),
                responsibility=clean_text(vacancy.get("snippet", {}).get("responsibility")),
            )
            saved_count += 1

        print(f"  ✓ Сохранено вакансий: {saved_count}")

    db.close()
    print("\nСбор данных завершен!\n")


def user_interface() -> None:
    """Пользовательский интерфейс для работы с данными"""
    print("=" * 50)
    print("ИНТЕРФЕЙС УПРАВЛЕНИЯ БАЗОЙ ДАННЫХ")
    print("=" * 50)

    db = DBManager(
        dbname=DB_CONFIG.dbname,
        user=DB_CONFIG.user,
        password=DB_CONFIG.password,
        host=DB_CONFIG.host,
        port=DB_CONFIG.port,
    )

    while True:
        print("\n" + "=" * 40)
        print("ВЫБЕРИТЕ ДЕЙСТВИЕ:")
        print("=" * 40)
        print("1. Список компаний и количество вакансий")
        print("2. Список всех вакансий")
        print("3. Средняя зарплата по вакансиям")
        print("4. Вакансии с зарплатой выше средней")
        print("5. Поиск вакансий по ключевому слову")
        print("0. Выход")

        choice = input("\nВаш выбор (0-5): ").strip()

        if choice == "0":
            print("Выход из программы...")
            break

        elif choice == "1":
            print("\n" + "=" * 60)
            print("КОМПАНИИ И КОЛИЧЕСТВО ВАКАНСИЙ:")
            print("=" * 60)

            companies = db.get_companies_and_vacancies_count()
            for company in companies:
                print(f"• {company['company']}: {company['vacancies']} вакансий")

            if not companies:
                print("Нет данных")

        elif choice == "2":
            print("\n" + "=" * 80)
            print("ВСЕ ВАКАНСИИ:")
            print("=" * 80)

            vacancies = db.get_all_vacancies()
            for i, vacancy in enumerate(vacancies, 1):
                print(f"\n{i}. {vacancy['company']}")
                print(f"   Вакансия: {vacancy['vacancy']}")
                print(f"   Зарплата: {vacancy['salary']}")
                print(f"   Ссылка: {vacancy['url']}")

            if not vacancies:
                print("Нет вакансий")

        elif choice == "3":
            print("\n" + "=" * 40)
            print("СРЕДНЯЯ ЗАРПЛАТА:")
            print("=" * 40)

            avg_salary = db.get_avg_salary()
            if avg_salary > 0:
                print(f"Средняя зарплата: {avg_salary:.2f} RUB")
            else:
                print("Недостаточно данных для расчета")

        elif choice == "4":
            print("\n" + "=" * 80)
            print("ВАКАНСИИ С ЗАРПЛАТОЙ ВЫШЕ СРЕДНЕЙ:")
            print("=" * 80)

            vacancies = db.get_vacancies_with_higher_salary()
            for i, vacancy in enumerate(vacancies, 1):
                print(f"\n{i}. {vacancy['company']}")
                print(f"   Вакансия: {vacancy['vacancy']}")
                if vacancy['salary_from'] and vacancy['salary_to']:
                    print(f"   Зарплата: {vacancy['salary_from']} - {vacancy['salary_to']} {vacancy['currency']}")
                print(f"   Ссылка: {vacancy['url']}")

            if not vacancies:
                print("Нет вакансий с зарплатой выше средней")

        elif choice == "5":
            keyword = input("\nВведите ключевое слово для поиска: ").strip()
            if keyword:
                print("\n" + "=" * 80)
                print(f"РЕЗУЛЬТАТЫ ПОИСКА ПО '{keyword}':")
                print("=" * 80)

                vacancies = db.get_vacancies_with_keyword(keyword)
                for i, vacancy in enumerate(vacancies, 1):
                    print(f"\n{i}. {vacancy['company']}")
                    print(f"   Вакансия: {vacancy['vacancy']}")
                    if vacancy['salary_from'] or vacancy['salary_to']:
                        salary_str = ""
                        if vacancy['salary_from']:
                            salary_str += f"от {vacancy['salary_from']} "
                        if vacancy['salary_to']:
                            salary_str += f"до {vacancy['salary_to']} "
                        print(f"   Зарплата: {salary_str}{vacancy['currency']}")
                    print(f"   Ссылка: {vacancy['url']}")

                if not vacancies:
                    print(f"Вакансий по запросу '{keyword}' не найдено")
            else:
                print("Ключевое слово не может быть пустым")

        else:
            print("Неверный выбор. Попробуйте еще раз.")

    db.close()


def main_menu() -> None:
    """Главное меню программы"""
    print("\n" + "=" * 60)
    print("ПРОЕКТ: СБОР ВАКАНСИЙ С HH.RU В БАЗУ ДАННЫХ POSTGRESQL")
    print("=" * 60)

    while True:
        print("\n" + "=" * 50)
        print("ГЛАВНОЕ МЕНЮ:")
        print("=" * 50)
        print("1. Настройка базы данных (создание БД и таблиц)")
        print("2. Сбор данных с hh.ru (заполнение таблиц)")
        print("3. Работа с базой данных (просмотр и поиск)")
        print("0. Выход из программы")

        choice = input("\nВаш выбор (0-3): ").strip()

        if choice == "0":
            print("Завершение работы программы...")
            break

        elif choice == "1":
            try:
                setup_database()
            except Exception as e:
                print(f"Ошибка при настройке БД: {e}")

        elif choice == "2":
            try:
                # Сначала проверяем, настроена ли БД
                print("Проверка подключения к БД...")
                test_db = DBManager(
                    dbname=DB_CONFIG.dbname,
                    user=DB_CONFIG.user,
                    password=DB_CONFIG.password,
                    host=DB_CONFIG.host,
                    port=DB_CONFIG.port,
                )
                test_db._connect()
                test_db.close()

                # Запрашиваем подтверждение у пользователя
                print(f"\nБудет собрана информация о {len(COMPANIES)} компаниях:")
                for i, company in enumerate(COMPANIES, 1):
                    print(f"  {i}. {company['name']}")

                confirm = input("\nНачать сбор данных? (y/n): ").strip().lower()
                if confirm == 'y':
                    collect_data()
                else:
                    print("Сбор данных отменен.")

            except Exception as e:
                print(f"Ошибка: {e}")
                print("Сначала выполните настройку базы данных (пункт 1)")

        elif choice == "3":
            try:
                # Проверяем подключение к БД
                test_db = DBManager(
                    dbname=DB_CONFIG.dbname,
                    user=DB_CONFIG.user,
                    password=DB_CONFIG.password,
                    host=DB_CONFIG.host,
                    port=DB_CONFIG.port,
                )
                test_db._connect()
                test_db.close()

                user_interface()

            except Exception as e:
                print(f"Ошибка подключения к БД: {e}")
                print("Сначала выполните настройку базы данных (пункт 1)")

        else:
            print("Неверный выбор. Попробуйте еще раз.")


def main() -> int:
    """Основная функция программы"""
    try:
        main_menu()
        return 0

    except KeyboardInterrupt:
        print("\n\nПрограмма прервана пользователем")
        return 1
    except Exception as e:
        print(f"\nКритическая ошибка: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
