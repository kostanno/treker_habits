# Dockerfile для Django приложения
FROM python:3.11-slim

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Создаем не-root пользователя
RUN useradd -m -u 1000 appuser
WORKDIR /app
RUN chown appuser:appuser /app

# Копируем зависимости
COPY --chown=appuser:appuser requirements.txt .

# Устанавливаем Python зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код приложения
COPY --chown=appuser:appuser . .

# Переключаемся на non-root пользователя
USER appuser

# Собираем статику при старте
RUN python manage.py collectstatic --noinput

# Порт для приложения
EXPOSE 8000

# Команда запуска через gunicorn
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]