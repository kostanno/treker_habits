import logging
from datetime import datetime, timedelta
from celery import shared_task
import telegram
from django.conf import settings
from django.utils import timezone
from habits.models import Habit

logger = logging.getLogger(__name__)


@shared_task
def send_telegram_reminders():
    """Отправка напоминаний о привычках через Telegram"""

    if not settings.TELEGRAM_BOT_TOKEN:
        logger.error('TELEGRAM_BOT_TOKEN не настроен')
        return

    try:
        bot = telegram.Bot(token=settings.TELEGRAM_BOT_TOKEN)
    except Exception as e:
        logger.error(f'Ошибка создания бота: {e}')
        return

    now = timezone.now()
    current_time = now.time()

    # Ищем привычки, которые нужно выполнить в ближайшие 30 минут
    start_time = (datetime.combine(datetime.today(), current_time) - timedelta(minutes=30)).time()
    end_time = (datetime.combine(datetime.today(), current_time) + timedelta(minutes=30)).time()

    habits = Habit.objects.filter(
        time__range=(start_time, end_time)
    ).select_related('user__telegram')

    for habit in habits:
        # Проверяем, есть ли у пользователя Telegram
        if not hasattr(habit.user, 'telegram') or not habit.user.telegram.is_active:
            continue

        # Проверяем периодичность
        last_completion = habit.completions.order_by('-date').first()
        if last_completion:
            days_since_last = (now.date() - last_completion.date).days
            if days_since_last < habit.periodicity:
                continue

        message = f"⏰ Напоминание о привычке!\n\n"
        message += f"📌 {habit.action}\n"
        message += f"📍 Место: {habit.place}\n"
        message += f"⏰ Время: {habit.time.strftime('%H:%M')}\n"
        message += f"⏳ Длительность: {habit.duration} секунд\n"

        if habit.reward:
            message += f" Вознаграждение: {habit.reward}\n"

        try:
            bot.send_message(
                chat_id=habit.user.telegram.chat_id,
                text=message
            )
            logger.info(f'Напоминание отправлено пользователю {habit.user.username}')
        except telegram.error.TelegramError as e:
            logger.error(f'Ошибка отправки сообщения: {e}')
            habit.user.telegram.is_active = False
            habit.user.telegram.save()