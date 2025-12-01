#!/usr/bin/env python3
"""Тестовый скрипт для проверки API"""
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    print("ERROR: OPENAI_API_KEY not found!")
    exit(1)

print(f"API Key found: {OPENAI_API_KEY[:10]}...{OPENAI_API_KEY[-4:]}")
print(f"Base URL: https://api.proxyapi.ru/openai/v1")

client = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url="https://api.proxyapi.ru/openai/v1",
)

print("\n" + "="*50)
print("Testing API connection...")
print("="*50)

try:
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "Ты помощник."},
            {"role": "user", "content": "Скажи 'Привет'"}
        ],
        timeout=30
    )
    print("✅ SUCCESS!")
    print(f"Response: {response.choices[0].message.content}")
except Exception as e:
    print(f"❌ ERROR: {type(e).__name__}")
    print(f"Message: {str(e)}")
    import traceback
    traceback.print_exc()

