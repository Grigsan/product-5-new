# Инструкция: GitHub → Деплой

## Шаг 1: Отправка на GitHub

### 1.1. Создайте репозиторий на GitHub
- Зайдите на https://github.com
- Нажмите "New repository"
- Название: `product-namer` (или любое другое)
- Выберите Public или Private
- НЕ добавляйте README, .gitignore, license (у нас уже есть)

### 1.2. Отправьте код на GitHub

```bash
# В папке product_namer
git commit -m "Initial commit: Product name generator agent"

# Добавьте remote (замените YOUR_USERNAME на ваш GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/product-namer.git

# Отправьте код
git branch -M main
git push -u origin main
```

## Шаг 2: Деплой на сервер

### Вариант A: Клонирование с GitHub (рекомендуется)

```bash
# На сервере (ssh root@5.129.195.214)
cd /root
git clone https://github.com/YOUR_USERNAME/product-namer.git
cd product-namer

# Создайте .env файл
nano .env
# Добавьте: OPENAI_API_KEY=sk-fgzSiGuVwoXfaXviuILhFpJXQZLBg0Kc

# Установите Docker (если не установлен)
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
apt install -y docker-compose

# Запустите
docker-compose up -d --build
```

### Вариант B: Прямое копирование (если нет GitHub)

```bash
# На локальной машине
cd product_namer
rsync -avz --exclude '__pycache__' --exclude '*.pyc' --exclude '.git' \
    --exclude 'test_*.py' --exclude '*.txt' --exclude '*.md' \
    --exclude 'start_server.bat' \
    ./ root@5.129.195.214:/root/product_namer/
```

## Преимущества GitHub подхода:

✅ Версионирование кода
✅ Резервная копия
✅ Легкое обновление на сервере: `git pull`
✅ Возможность отката изменений
✅ История изменений

## Обновление на сервере (после изменений):

```bash
# На сервере
cd /root/product-namer
git pull
docker-compose up -d --build
```

