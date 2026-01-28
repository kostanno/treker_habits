import os
from celery import Celery

# Устанавливаем переменную окружения для настроек Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('config')

# Используем строку для настройки Celery
app.config_from_object('django.conf:settings', namespace='CELERY')

# Автоматическое обнаружение задач в приложениях Django
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')


# Настройка периодических задач
from celery.schedules import crontab

app.conf.beat_schedule = {
    'send-habit-reminders': {
        'task': 'bot.tasks.send_telegram_reminders',
        'schedule': crontab(minute='*/30'),  # Каждые 30 минут
    },
}