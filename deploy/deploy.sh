#!/bin/bash

# Скрипт для деплоя на сервер

set -e

echo "🚀 Начало деплоя Habit Tracker..."

# Переменные
PROJECT_DIR="/opt/habit-tracker"
DOCKER_COMPOSE_FILE="$PROJECT_DIR/docker-compose.yml"
ENV_FILE="$PROJECT_DIR/.env.prod"

# Создаем директорию если не существует
if [ ! -d "$PROJECT_DIR" ]; then
    echo "📁 Создаем директорию проекта..."
    sudo mkdir -p $PROJECT_DIR
    sudo chown -R $USER:$USER $PROJECT_DIR
fi

# Копируем файлы проекта
echo "📦 Копируем файлы проекта..."
cp -r . $PROJECT_DIR/

# Создаем .env файл если не существует
if [ ! -f "$ENV_FILE" ]; then
    echo "⚙️ Создаем .env.prod файл..."
    cp .env.example $ENV_FILE
    echo "⚠️ Не забудьте настроить переменные окружения в $ENV_FILE"
fi

# Устанавливаем Docker и Docker Compose если не установлены
if ! command -v docker &> /dev/null; then
    echo "🐳 Устанавливаем Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
    rm get-docker.sh
fi

if ! command -v docker-compose &> /dev/null; then
    echo "🐳 Устанавливаем Docker Compose..."
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
fi

# Останавливаем старые контейнеры
echo "🛑 Останавливаем старые контейнеры..."
cd $PROJECT_DIR
docker-compose down || true

# Запускаем новые контейнеры
echo "🚀 Запускаем контейнеры..."
docker-compose up -d --build

# Выполняем миграции
echo "🔄 Выполняем миграции..."
docker-compose exec web python manage.py migrate

# Собираем статику
echo "📁 Собираем статику..."
docker-compose exec web python manage.py collectstatic --noinput

# Создаем суперпользователя если не существует
echo "👤 Создаем суперпользователя..."
docker-compose exec web python manage.py createsuperuser --noinput || true

echo "✅ Деплой завершен успешно!"
echo "🌐 Приложение доступно по адресу: http://$(curl -s ifconfig.me)"