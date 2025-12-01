#!/usr/bin/env python3
"""
Автономный агент для подбора названий продуктов.
По описанию продукта из статьи на сайте предлагает 5 вариантов названия.
"""

import sys
import json
import requests
from bs4 import BeautifulSoup
from typing import List, Dict
from openai_module import ask_openai
from tenacity import retry, stop_after_attempt, wait_exponential


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def fetch_url_content(url: str) -> str:
    """
    Загружает HTML по URL и извлекает чистый текст.
    
    Args:
        url (str): URL веб-страницы
        
    Returns:
        str: Очищенный текст страницы
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        # Удаляем скрипты и стили
        for script in soup(["script", "style", "meta", "link"]):
            script.decompose()
        
        clean_text = soup.get_text(separator=' ', strip=True)
        
        # Ограничиваем длину текста для экономии токенов и избежания ошибок
        # GPT-4o имеет лимит контекста, но для описания продукта достаточно 3000 символов
        max_length = 3000
        if len(clean_text) > max_length:
            print(f"[FETCH] Text too long ({len(clean_text)} chars), truncating to {max_length}")
            clean_text = clean_text[:max_length] + "..."
        
        print(f"[FETCH] Extracted {len(clean_text)} characters of text")
        return clean_text
    except requests.RequestException as e:
        raise Exception(f"Failed to fetch URL content: {str(e)}")


def generate_product_names(description: str) -> List[Dict[str, str]]:
    """
    Генерирует 5 вариантов названия для продукта на основе описания.
    
    Args:
        description (str): Описание продукта из статьи
        
    Returns:
        List[Dict[str, str]]: Список из 5 словарей с полями 'name' и 'reason'
    """
    print(f"[AGENT] Generating names from {len(description)} chars of text...")
    
    # Ограничиваем размер описания для API
    if len(description) > 3000:
        description = description[:3000] + "..."
        print(f"[AGENT] Description truncated to 3000 chars for API")
    
    system_prompt = """Ты креативный маркетолог и специалист по неймингу. 

ВАЖНО: Даже если описание продукта краткое или неполное, ты ОБЯЗАТЕЛЬНО должен предложить 5 вариантов названий на основе той информации, которая есть.

Твоя задача - предложить 5 уникальных и привлекательных названий для продукта на основе его описания.

Каждое название должно быть:
- Запоминающимся и оригинальным
- Соответствовать сути продукта (даже если описание краткое)
- Подходить для использования в маркетинге

КРИТИЧЕСКИ ВАЖНО: Верни ответ СТРОГО в формате JSON, БЕЗ дополнительных пояснений:
{
    "names": [
        {"name": "Название 1", "reason": "Объяснение"},
        {"name": "Название 2", "reason": "Объяснение"},
        {"name": "Название 3", "reason": "Объяснение"},
        {"name": "Название 4", "reason": "Объяснение"},
        {"name": "Название 5", "reason": "Объяснение"}
    ]
}

НЕ пиши "I'm sorry" или другие извинения. Просто верни JSON с 5 названиями, основываясь на доступной информации."""

    try:
        print("[AGENT] Sending request to OpenAI...")
        response = ask_openai(system_prompt, description)
        print(f"[AGENT] Received response from OpenAI ({len(response)} chars)")
        print(f"[AGENT] Response preview (first 500 chars): {response[:500]}")
        
        # Пытаемся извлечь JSON из ответа
        # Иногда модель может добавить пояснения до или после JSON
        response = response.strip()
        print("[AGENT] Parsing JSON from response...")
        
        # Ищем JSON в ответе - пробуем несколько способов
        json_start = response.find('{')
        json_end = response.rfind('}') + 1
        
        if json_start != -1 and json_end > json_start:
            json_str = response[json_start:json_end]
            print(f"[AGENT] Extracted JSON string (length: {len(json_str)})")
            try:
                result = json.loads(json_str)
            except json.JSONDecodeError as e:
                print(f"[AGENT] JSON decode error: {str(e)}")
                print(f"[AGENT] Problematic JSON: {json_str[:500]}")
                # Пробуем найти JSON в другом месте
                import re
                json_match = re.search(r'\{[^{}]*"names"[^{}]*\[[^\]]*\][^{}]*\}', response, re.DOTALL)
                if json_match:
                    json_str = json_match.group(0)
                    result = json.loads(json_str)
                else:
                    raise ValueError(f"Не удалось распарсить JSON: {str(e)}")
            
            if 'names' in result and isinstance(result['names'], list):
                # Проверяем, что у нас ровно 5 названий
                names = result['names'][:5]  # Берем первые 5, если больше
                print(f"[AGENT] Found {len(names)} names in response")
                if len(names) < 5:
                    # Если меньше 5, все равно возвращаем что есть
                    print(f"[AGENT] WARNING: Only {len(names)} names received, expected 5, but returning what we have")
                    # Не бросаем ошибку, просто возвращаем что есть
                print("[AGENT] Successfully generated names!")
                return names
            else:
                print(f"[AGENT] Response structure: {list(result.keys()) if isinstance(result, dict) else type(result)}")
                raise ValueError("Неверный формат ответа: отсутствует поле 'names'")
        else:
            print(f"[AGENT] No JSON brackets found. Full response: {response[:1000]}")
            raise ValueError(f"JSON не найден в ответе. Ответ начинается с: {response[:200]}")
            
    except json.JSONDecodeError as e:
        print(f"[AGENT] JSON decode error: {str(e)}")
        print(f"[AGENT] Response preview: {response[:500]}")
        raise Exception(f"Не удалось распарсить ответ от AI. Попробуйте еще раз.")
    except Exception as e:
        error_type = type(e).__name__
        error_msg = str(e)
        print(f"[AGENT] Error type: {error_type}, Message: {error_msg}")
        
        # Если это RetryError, извлекаем реальную причину
        if "RetryError" in error_type:
            import re
            match = re.search(r'(?:Exception|Error)[:\s]+([^<\n]+)', error_msg)
            if match:
                inner_error = match.group(1).strip()
                print(f"[AGENT] Extracted inner error from RetryError: {inner_error}")
                error_msg = inner_error
        
        # Передаем ошибку дальше с понятным сообщением
        if "Ошибка API" in error_msg or "Превышено" in error_msg or "лимит" in error_msg.lower():
            raise Exception(error_msg)  # Уже обработанная ошибка
        else:
            raise Exception(f"Ошибка при генерации названий: {error_msg}")


def run(url: str) -> str:
    """
    Главная функция агента. Выполняет полный цикл работы:
    1. Загружает HTML по URL
    2. Извлекает описание продукта
    3. Генерирует 5 вариантов названий
    
    Args:
        url (str): URL веб-страницы с описанием продукта
        
    Returns:
        str: JSON-строка с результатами (5 названий с объяснениями)
    """
    try:
        # Шаг 1: Загрузка и очистка HTML
        print(f"Загружаю содержимое страницы: {url}")
        clean_text = fetch_url_content(url)
        print(f"Извлечено {len(clean_text)} символов текста")
        
        # Шаг 2: Генерация названий
        print("Генерирую варианты названий...")
        names = generate_product_names(clean_text)
        
        # Формируем результат
        result = {
            "url": url,
            "names": names
        }
        
        return json.dumps(result, ensure_ascii=False, indent=2)
        
    except Exception as e:
        error_result = {
            "error": str(e),
            "url": url
        }
        return json.dumps(error_result, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python agent.py <url>")
        print("Пример: python agent.py https://example.com/product")
        sys.exit(1)
    
    url = sys.argv[1]
    result = run(url)
    print("\n" + "="*50)
    print("РЕЗУЛЬТАТ:")
    print("="*50)
    print(result)


