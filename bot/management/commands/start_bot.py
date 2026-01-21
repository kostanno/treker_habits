import logging
from django.core.management.base import BaseCommand
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from django.conf import settings
from django.contrib.auth import get_user_model
from bot.models import TelegramUser

User = get_user_model()
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    chat_id = update.effective_chat.id
    username = update.effective_user.username

    # Ищем пользователя по username (предполагаем, что username в Telegram совпадает с username в системе)
    try:
        user = User.objects.get(username=username)

        # Создаем или обновляем запись TelegramUser
        telegram_user, created = TelegramUser.objects.update_or_create(
            user=user,
            defaults={
                'chat_id': chat_id,
                'username': username,
                'is_active': True
            }
        )

        if created:
            message = "🎉 Бот успешно подключен! Вы будете получать напоминания о привычках."
        else:
            message = "✅ Бот переподключен! Вы снова будете получать напоминания."

    except User.DoesNotExist:
        message = (
            "⚠️ Пользователь не найден в системе.\n\n"
            "Пожалуйста:\n"
            "1. Зарегистрируйтесь на сайте\n"
            "2. Используйте тот же username, что и в Telegram\n"
            "3. Повторно запустите бота командой /start"
        )

    await update.message.reply_text(message)


class Command(BaseCommand):
    help = 'Запуск Telegram бота'

    def handle(self, *args, **options):
        """Запуск бота"""
        if not settings.TELEGRAM_BOT_TOKEN:
            self.stderr.write('TELEGRAM_BOT_TOKEN не настроен')
            return

        application = Application.builder().token(settings.TELEGRAM_BOT_TOKEN).build()

        # Регистрируем обработчики команд
        application.add_handler(CommandHandler("start", start))

        self.stdout.write('Бот запущен...')

        # Запускаем бота
        application.run_polling()