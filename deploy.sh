#!/bin/bash

# Скрипт деплоя на Timeweb сервер
# Использование: ./deploy.sh

echo "=========================================="
echo "Деплой агента подбора названий продуктов"
echo "=========================================="

# Цвета для вывода
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Проверка наличия .env файла
if [ ! -f .env ]; then
    echo -e "${RED}ОШИБКА: Файл .env не найден!${NC}"
    echo "Создайте файл .env с переменной OPENAI_API_KEY"
    exit 1
fi

echo -e "${GREEN}✓ .env файл найден${NC}"

# Остановка и удаление старых контейнеров
echo -e "${YELLOW}Останавливаем старые контейнеры...${NC}"
docker-compose down 2>/dev/null || true

# Сборка образа
echo -e "${YELLOW}Собираем Docker образ...${NC}"
docker-compose build

# Запуск контейнеров
echo -e "${YELLOW}Запускаем контейнеры...${NC}"
docker-compose up -d

# Проверка статуса
echo -e "${YELLOW}Проверяем статус...${NC}"
sleep 3
docker-compose ps

echo ""
echo -e "${GREEN}=========================================="
echo "Деплой завершен!"
echo "==========================================${NC}"
echo ""
echo "Приложение доступно по адресу:"
echo "http://5.129.195.214:5003"
echo ""
echo "Проверка логов:"
echo "docker-compose logs -f"
echo ""

