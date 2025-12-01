#!/usr/bin/env python3
"""
Тестовый скрипт для проверки работы агента.
"""

import sys
import os

# Добавляем текущую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent import run

def test_agent():
    """Тестирует агента с тестовым URL"""
    
    # Тестовые URL (можно заменить на свои)
    # Примеры реальных URL для тестирования:
    test_urls = [
        "https://www.wildberries.ru",  # Можно указать конкретный товар
        "https://www.ozon.ru",  # Можно указать конкретный товар
        "https://market.yandex.ru",  # Можно указать конкретный товар
        "https://www.apple.com/iphone-15-pro/",
    ]
    
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ АГЕНТА ДЛЯ ПОДБОРА НАЗВАНИЙ ПРОДУКТОВ")
    print("=" * 60)
    print()
    
    # Проверяем наличие .env файла
    if not os.path.exists('.env'):
        print("⚠️  ВНИМАНИЕ: Файл .env не найден!")
        print("Создайте файл .env в папке product_namer с содержимым:")
        print("OPENAI_API_KEY=ваш_ключ_здесь")
        print()
        return
    
    # Тестируем первый URL
    test_url = test_urls[0]
    print(f"Тестирую с URL: {test_url}")
    print("-" * 60)
    print()
    
    try:
        result = run(test_url)
        print(result)
        print()
        print("=" * 60)
        print("✅ ТЕСТ ЗАВЕРШЕН УСПЕШНО")
        print("=" * 60)
    except Exception as e:
        print(f"❌ ОШИБКА: {str(e)}")
        print()
        print("Проверьте:")
        print("1. Файл .env создан и содержит правильный OPENAI_API_KEY")
        print("2. Интернет-соединение работает")
        print("3. URL доступен")

if __name__ == "__main__":
    test_agent()

