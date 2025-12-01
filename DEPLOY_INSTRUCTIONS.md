# Инструкция по деплою на Timeweb

## Данные сервера

- **IP адрес:** 5.129.195.214
- **SSH:** `ssh root@5.129.195.214`
- **Порты:** 5003 (открыт для веб-приложения)

## Подготовка сервера

### 1. Подключение к серверу

```bash
ssh root@5.129.195.214
# Введите root-пароль
```

### 2. Установка Docker и Docker Compose

```bash
# Обновление системы
apt update && apt upgrade -y

# Установка Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Установка Docker Compose
apt install docker-compose -y

# Проверка установки
docker --version
docker-compose --version
```

### 3. Копирование проекта на сервер

**Вариант A: Через git (если есть репозиторий)**
```bash
cd /root
git clone <ваш-репозиторий>
cd product_namer
```

**Вариант B: Через scp (с локальной машины)**
```bash
# На локальной машине
scp -r product_namer root@5.129.195.214:/root/
```

**Вариант C: Через rsync (рекомендуется)**
```bash
# На локальной машине
rsync -avz --exclude '__pycache__' --exclude '*.pyc' product_namer/ root@5.129.195.214:/root/product_namer/
```

### 4. Создание .env файла на сервере

```bash
cd /root/product_namer
nano .env
```

Добавьте:
```
OPENAI_API_KEY=ваш_ключ_здесь
```

Сохраните (Ctrl+O, Enter, Ctrl+X)

### 5. Запуск приложения

```bash
cd /root/product_namer
chmod +x deploy.sh
./deploy.sh
```

Или вручную:
```bash
docker-compose up -d --build
```

### 6. Проверка работы

```bash
# Проверка контейнеров
docker ps

# Просмотр логов
docker-compose logs -f

# Проверка доступности
curl http://localhost:5003
```

### 7. Открытие порта в брандмауэре (если нужно)

```bash
# Если используется ufw
ufw allow 5003/tcp

# Если используется firewalld
firewall-cmd --permanent --add-port=5003/tcp
firewall-cmd --reload
```

## Доступ к приложению

После деплоя приложение будет доступно по адресу:
```
http://5.129.195.214:5003
```

## Управление

### Остановка
```bash
docker-compose down
```

### Перезапуск
```bash
docker-compose restart
```

### Обновление
```bash
# Обновить код
git pull  # или скопировать новые файлы

# Пересобрать и перезапустить
docker-compose up -d --build
```

### Просмотр логов
```bash
docker-compose logs -f web
```

## Автозапуск при перезагрузке

Docker Compose уже настроен на автозапуск через `restart: unless-stopped` в docker-compose.yml

## Проблемы и решения

### Порт занят
```bash
# Проверить что использует порт
netstat -tulpn | grep 5003

# Остановить процесс
kill -9 <PID>
```

### Ошибки Docker
```bash
# Очистка
docker system prune -a

# Пересборка без кэша
docker-compose build --no-cache
```

### Проблемы с правами
```bash
chmod +x deploy.sh
chmod 644 .env
```

