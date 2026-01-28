#!/bin/bash

# Скрипт настройки сервера

set -e

echo "🛠️ Настройка сервера для Habit Tracker..."

# Обновляем пакеты
echo "🔄 Обновляем пакеты..."
sudo apt-get update
sudo apt-get upgrade -y

# Устанавливаем базовые утилиты
echo "📦 Устанавливаем утилиты..."
sudo apt-get install -y \
    curl \
    wget \
    git \
    htop \
    nginx \
    certbot \
    python3-certbot-nginx \
    fail2ban \
    ufw

# Настраиваем firewall
echo "🛡️ Настраиваем firewall..."
sudo ufw --force enable
sudo ufw allow ssh
sudo ufw allow http
sudo ufw allow https
sudo ufw allow 8000
sudo ufw reload

# Настраиваем fail2ban
echo "🚫 Настраиваем fail2ban..."
sudo systemctl enable fail2ban
sudo systemctl start fail2ban

# Создаем пользователя для приложения
echo "👤 Создаем пользователя..."
if ! id -u appuser >/dev/null 2>&1; then
    sudo useradd -m -s /bin/bash appuser
    sudo usermod -aG docker appuser
fi

# Настраиваем Nginx как reverse proxy
echo "🌐 Настраиваем Nginx..."
sudo tee /etc/nginx/sites-available/habit-tracker > /dev/null <<EOF
server {
    listen 80;
    server_name _;

    location /static/ {
        alias /opt/habit-tracker/static/;
        expires 30d;
    }

    location /media/ {
        alias /opt/habit-tracker/media/;
        expires 30d;
    }

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF

sudo ln -sf /etc/nginx/sites-available/habit-tracker /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl restart nginx

# Создаем systemd сервис для автостарта
echo "⚙️ Создаем systemd сервис..."
sudo tee /etc/systemd/system/habit-tracker.service > /dev/null <<EOF
[Unit]
Description=Habit Tracker Docker Compose
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/opt/habit-tracker
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable habit-tracker.service

echo "✅ Настройка сервера завершена!"
echo "📝 Для продолжения:"
echo "1. Скопируйте проект на сервер"
echo "2. Настройте .env.prod файл"
echo "3. Запустите deploy.sh"