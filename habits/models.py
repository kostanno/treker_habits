from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

User = get_user_model()


class Habit(models.Model):
    """Модель привычки"""

    PERIOD_CHOICES = [
        (1, 'Каждый день'),
        (2, 'Каждые 2 дня'),
        (3, 'Каждые 3 дня'),
        (4, 'Каждые 4 дня'),
        (5, 'Каждые 5 дней'),
        (6, 'Каждые 6 дней'),
        (7, 'Раз в неделю'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Пользователь',
        related_name='habits'
    )

    place = models.CharField(
        max_length=255,
        verbose_name='Место выполнения',
        help_text='Где выполнять привычку'
    )

    time = models.TimeField(
        verbose_name='Время выполнения',
        help_text='Во сколько выполнять привычку'
    )

    action = models.CharField(
        max_length=255,
        verbose_name='Действие',
        help_text='Что именно делать'
    )

    is_pleasant = models.BooleanField(
        default=False,
        verbose_name='Приятная привычка'
    )

    related_habit = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Связанная привычка',
        help_text='Приятная привычка для вознаграждения'
    )

    periodicity = models.PositiveIntegerField(
        choices=PERIOD_CHOICES,
        default=1,
        verbose_name='Периодичность (дни)'
    )

    reward = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        verbose_name='Вознаграждение',
        help_text='Чем себя вознаградить'
    )

    duration = models.PositiveIntegerField(
        verbose_name='Время на выполнение (секунды)',
        help_text='Сколько времени займет выполнение'
    )

    is_public = models.BooleanField(
        default=False,
        verbose_name='Публичная привычка'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Дата обновления'
    )

    def clean(self):
        """Валидация данных перед сохранением"""
        errors = {}

        # 1. Время выполнения не больше 120 секунд
        if self.duration > 120:
            errors['duration'] = 'Время выполнения не может превышать 120 секунд'

        # 2. Нельзя выполнять привычку реже, чем 1 раз в 7 дней
        if self.periodicity > 7:
            errors['periodicity'] = 'Нельзя выполнять привычку реже, чем 1 раз в 7 дней'

        # 3. У приятной привычки не может быть вознаграждения или связанной привычки
        if self.is_pleasant:
            if self.reward:
                errors['reward'] = 'У приятной привычки не может быть вознаграждения'
            if self.related_habit:
                errors['related_habit'] = 'У приятной привычки не может быть связанной привычки'

        # 4. В связанные привычки могут попадать только приятные привычки
        if self.related_habit and not self.related_habit.is_pleasant:
            errors['related_habit'] = 'Связанная привычка должна быть приятной'

        # 5. Исключить одновременный выбор связанной привычки и указания вознаграждения
        if self.related_habit and self.reward:
            errors['reward'] = 'Нельзя указывать и связанную привычку, и вознаграждение одновременно'
            errors['related_habit'] = 'Нельзя указывать и связанную привычку, и вознаграждение одновременно'

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        """Переопределяем save для вызова clean"""
        self.clean()
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'Привычка'
        verbose_name_plural = 'Привычки'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.action} в {self.time} в {self.place}"


class HabitCompletion(models.Model):
    """Модель для отслеживания выполнения привычек"""

    habit = models.ForeignKey(
        Habit,
        on_delete=models.CASCADE,
        related_name='completions'
    )

    date = models.DateField(auto_now_add=True)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['habit', 'date']
        verbose_name = 'Выполнение привычки'
        verbose_name_plural = 'Выполнения привычек'

    def __str__(self):
        return f"{self.habit} - {self.date}"