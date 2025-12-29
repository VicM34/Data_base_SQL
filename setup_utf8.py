import locale
import os
import sys


def setup_windows_utf8():
    """Настройка UTF-8 для Windows"""
    if sys.platform == "win32":
        print("Настройка UTF-8 для Windows...")

        # 1. Устанавливаем переменные окружения
        os.environ['PYTHONUTF8'] = '1'
        os.environ['PYTHONIOENCODING'] = 'utf-8'

        # 2. Пытаемся установить локаль
        try:
            locale.setlocale(locale.LC_ALL, 'ru_RU.UTF-8')
        except locale.Error:
            try:
                locale.setlocale(locale.LC_ALL, '')
            except:
                pass

        # 3. Переконфигурируем стандартные потоки
        if sys.version_info >= (3, 7):
            try:
                sys.stdin.reconfigure(encoding='utf-8')
                sys.stdout.reconfigure(encoding='utf-8')
                sys.stderr.reconfigure(encoding='utf-8')
            except:
                pass

        print("✅ UTF-8 настроен для Windows")

    return True


def check_encoding():
    """Проверка текущей кодировки"""
    print("\nТекущие настройки кодировки:")
    print(f"  Платформа: {sys.platform}")
    print(f"  Файловая система: {sys.getfilesystemencoding()}")
    print(f"  Stdout: {sys.stdout.encoding}")
    print(f"  Stdin: {sys.stdin.encoding}")
    print(f"  Stderr: {sys.stderr.encoding}")
    print(f"  PYTHONUTF8: {os.environ.get('PYTHONUTF8', 'не установлен')}")
    print(f"  PYTHONIOENCODING: {os.environ.get('PYTHONIOENCODING', 'не установлен')}")

    # Тест кириллицы
    test_text = "Тест UTF-8: русский текст - ✅"
    print(f"\nТест кириллицы: {test_text}")

    return True


if __name__ == "__main__":
    setup_windows_utf8()
    check_encoding()
