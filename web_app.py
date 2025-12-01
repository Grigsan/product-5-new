from flask import Flask, render_template, request
import json
import os
import logging
from agent import run

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Указываем правильный путь к шаблонам
template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
app = Flask(__name__, template_folder=template_dir)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        url = request.form.get('url')
        logger.info(f"POST request with URL: {url}")
        
        if not url:
            return render_template('index.html', error="URL обязателен для заполнения")
        
        try:
            logger.info("Starting agent...")
            print(f"[WEB] Starting agent for URL: {url}")
            
            # Запускаем агента
            result_json = run(url)
            logger.info("Agent completed")
            print(f"[WEB] Agent completed")
            
            result = json.loads(result_json)
            
            # Проверяем, есть ли ошибка
            if 'error' in result:
                logger.error(f"Agent error: {result['error']}")
                return render_template('index.html', error=result['error'], url=url)
            
            logger.info(f"Success! Generated {len(result.get('names', []))} names")
            return render_template(
                'index.html',
                url=url,
                names=result.get('names', [])
            )
            
        except Exception as e:
            error_msg = str(e)
            error_type = type(e).__name__
            logger.exception(f"Exception type: {error_type}, message: {error_msg}")
            print(f"[WEB] ERROR type: {error_type}")
            print(f"[WEB] ERROR message: {error_msg}")
            
            # Извлекаем реальную ошибку из RetryError
            if "RetryError" in error_type or "RetryError" in error_msg:
                # Пытаемся найти реальную причину в сообщении
                import re
                # Ищем паттерны типа "Exception: ..." или "raised Exception"
                match = re.search(r'(?:Exception|Error)[:\s]+([^<\n]+)', error_msg)
                if match:
                    inner_error = match.group(1).strip()
                    print(f"[WEB] Extracted inner error: {inner_error}")
                    error_msg = inner_error
                
                user_error = f"Не удалось получить ответ от API после 3 попыток. Причина: {error_msg}. Проверьте баланс API на proxyapi.ru, интернет-соединение или попробуйте позже."
            elif "timeout" in error_msg.lower():
                user_error = "Превышено время ожидания. Сайт слишком большой или API отвечает медленно. Попробуйте другой URL."
            elif "Failed to fetch URL" in error_msg or "fetch" in error_msg.lower():
                user_error = "Не удалось загрузить страницу. Проверьте правильность URL и доступность сайта."
            elif "Ошибка API" in error_msg:
                user_error = error_msg  # Уже обработанная ошибка из openai_module
            else:
                user_error = f"Ошибка: {error_msg}"
            
            return render_template('index.html', error=user_error, url=url)
    
    logger.info("GET request")
    return render_template('index.html')

if __name__ == '__main__':
    import os
    port = int(os.getenv('PORT', 5003))
    host = os.getenv('HOST', '0.0.0.0')
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    print("=" * 50)
    print(f"Starting Flask server on {host}:{port}...")
    print(f"Open in browser: http://{host}:{port}")
    print("=" * 50)
    try:
        app.run(host=host, port=port, debug=debug)
    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
