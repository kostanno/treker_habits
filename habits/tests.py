import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Habit

User = get_user_model()


class HabitTests(APITestCase):
    """Тесты для привычек"""

    def setUp(self):
        """Настройка тестовых данных"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

        self.other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='testpass123'
        )

        self.pleasant_habit = Habit.objects.create(
            user=self.user,
            place='Дом',
            time='09:00:00',
            action='Пить кофе',
            is_pleasant=True,
            duration=60,
            is_public=True
        )

        self.useful_habit = Habit.objects.create(
            user=self.user,
            place='Парк',
            time='18:00:00',
            action='Бегать',
            is_pleasant=False,
            duration=120,
            reward='Смотреть сериал',
            is_public=False
        )

        self.client.force_authenticate(user=self.user)

    def test_create_habit_success(self):
        """Успешное создание привычки"""
        url = reverse('habits-list')
        data = {
            'place': 'Офис',
            'time': '10:00:00',
            'action': 'Делать зарядку',
            'is_pleasant': False,
            'duration': 90,
            'reward': 'Кофе',
            'is_public': True
        }

        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Habit.objects.count(), 3)

    def test_create_habit_with_exceeded_duration(self):
        """Создание привычки с превышением времени"""
        url = reverse('habits-list')
        data = {
            'place': 'Офис',
            'time': '10:00:00',
            'action': 'Делать зарядку',
            'is_pleasant': False,
            'duration': 150,  # > 120 секунд
            'reward': 'Кофе',
            'is_public': True
        }

        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_own_habit(self):
        """Обновление своей привычки"""
        url = reverse('habits-detail', args=[self.useful_habit.id])
        data = {'place': 'Стадион'}

        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.useful_habit.refresh_from_db()
        self.assertEqual(self.useful_habit.place, 'Стадион')

    def test_update_other_user_habit(self):
        """Попытка обновить чужую привычку"""
        self.client.force_authenticate(user=self.other_user)
        url = reverse('habits-detail', args=[self.useful_habit.id])
        data = {'place': 'Стадион'}

        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_habit_validation_both_reward_and_related(self):
        """Проверка валидации: нельзя указать и вознаграждение, и связанную привычку"""
        url = reverse('habits-list')
        data = {
            'place': 'Дом',
            'time': '19:00:00',
            'action': 'Читать',
            'is_pleasant': False,
            'related_habit': self.pleasant_habit.id,
            'reward': 'Шоколад',  # И связанная привычка, и вознаграждение
            'duration': 60,
            'is_public': False
        }

        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('related_habit', response.data)
        self.assertIn('reward', response.data)

    def test_public_habits_list(self):
        """Получение списка публичных привычек"""
        url = reverse('public-habits-list')

        # Неаутентифицированный пользователь тоже может видеть
        self.client.force_authenticate(user=None)

        response = self.client.get(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)  # Только публичные

    def test_habit_completion(self):
        """Отметка привычки как выполненной"""
        url = reverse('habits-complete', args=[self.useful_habit.id])

        response = self.client.post(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Повторная отметка
        response = self.client.post(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)


@pytest.mark.django_db
def test_habit_creation():
    """Тест создания привычки через pytest"""
    user = User.objects.create_user(
        username='pytestuser',
        password='testpass'
    )

    habit = Habit.objects.create(
        user=user,
        place='Test Place',
        time='12:00:00',
        action='Test Action',
        duration=100
    )

    assert habit.user == user
    assert habit.duration == 100
    assert habit.is_public == False  # По умолчанию