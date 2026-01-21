from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class TelegramUser(models.Model):
    """Модель для связи пользователя с Telegram"""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='telegram'
    )

    chat_id = models.BigIntegerField(
        verbose_name='ID чата в Telegram',
        unique=True
    )

    username = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        verbose_name='Имя пользователя в Telegram'
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name='Бот активен'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата подключения'
    )

    class Meta:
        verbose_name = 'Пользователь Telegram'
        verbose_name_plural = 'Пользователи Telegram'

    def __str__(self):
        return f"{self.user.username} - {self.chat_id}"