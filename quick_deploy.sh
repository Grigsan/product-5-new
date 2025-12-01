#!/bin/bash
# Быстрый деплой на Timeweb сервер

SERVER="root@5.129.195.214"
REMOTE_PATH="/root/product_namer"

echo "=========================================="
echo "Деплой на Timeweb сервер"
echo "=========================================="

# Проверка .env
if [ ! -f .env ]; then
    echo "ОШИБКА: Файл .env не найден!"
    exit 1
fi

echo "1. Копирование файлов на сервер..."
rsync -avz --exclude '__pycache__' --exclude '*.pyc' --exclude '.git' \
    --exclude 'test_*.py' --exclude '*.txt' --exclude '*.md' \
    --exclude 'start_server.bat' \
    ./ $SERVER:$REMOTE_PATH/

echo ""
echo "2. Подключение к серверу и запуск деплоя..."
ssh $SERVER << 'ENDSSH'
cd /root/product_namer

# Установка Docker (если не установлен)
if ! command -v docker &> /dev/null; then
    echo "Устанавливаем Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
fi

# Установка Docker Compose (если не установлен)
if ! command -v docker-compose &> /dev/null; then
    echo "Устанавливаем Docker Compose..."
    apt update
    apt install -y docker-compose
fi

# Остановка старых контейнеров
echo "Останавливаем старые контейнеры..."
docker-compose down 2>/dev/null || true

# Сборка и запуск
echo "Собираем и запускаем контейнеры..."
docker-compose up -d --build

# Проверка статуса
echo ""
echo "Статус контейнеров:"
docker-compose ps

echo ""
echo "Логи (последние 20 строк):"
docker-compose logs --tail=20
ENDSSH

echo ""
echo "=========================================="
echo "Деплой завершен!"
echo "=========================================="
echo ""
echo "Приложение доступно по адресу:"
echo "http://5.129.195.214:5003"
echo ""

