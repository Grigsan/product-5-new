import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Get OpenAI API key from environment
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not found in environment variables")

openai_client = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url="https://api.proxyapi.ru/openai/v1",
)

from tenacity import retry, stop_after_attempt, wait_exponential

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def ask_openai(system_prompt: str, user_message: str) -> str:
    """
    Sends a request to OpenAI API with both system prompt and user message.
    Implements retry logic with exponential backoff (как требуется в задании).
    
    Args:
        system_prompt (str): The system prompt that defines AI behavior
        user_message (str): The actual user message or content to process
        
    Returns:
        str: The response from OpenAI
    """
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message},
    ]
    
    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            temperature=0.7,
            timeout=60
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        error_msg = str(e)
        error_type = type(e).__name__
        
        # Улучшаем сообщения об ошибках
        if "timeout" in error_msg.lower() or "timed out" in error_msg.lower():
            raise Exception("Превышено время ожидания ответа от API. Попробуйте позже.")
        elif "rate limit" in error_msg.lower() or "429" in error_msg:
            raise Exception("Превышен лимит запросов. Подождите немного и попробуйте снова.")
        elif "401" in error_msg or "unauthorized" in error_msg.lower():
            raise Exception("Ошибка авторизации API. Проверьте API ключ.")
        elif "insufficient_quota" in error_msg.lower():
            raise Exception("Недостаточно средств на балансе API. Пополните баланс на proxyapi.ru")
        elif "connection" in error_msg.lower() or "network" in error_msg.lower():
            raise Exception("Проблема с подключением к интернету. Проверьте соединение.")
        else:
            raise Exception(f"Ошибка API ({error_type}): {error_msg}")
