from rest_framework import serializers
from .models import Habit, HabitCompletion
from django.contrib.auth import get_user_model

User = get_user_model()


class HabitSerializer(serializers.ModelSerializer):
    """Сериализатор для привычек"""

    class Meta:
        model = Habit
        fields = [
            'id', 'user', 'place', 'time', 'action',
            'is_pleasant', 'related_habit', 'periodicity',
            'reward', 'duration', 'is_public', 'created_at'
        ]
        read_only_fields = ['user', 'created_at']

    def validate(self, data):
        """Дополнительная валидация"""
        # Проверяем, что пользователь не меняет чужую привычку
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            if self.instance and self.instance.user != request.user:
                raise serializers.ValidationError(
                    'Вы не можете редактировать чужую привычку'
                )

        # Проверяем длительность
        if data.get('duration', 0) > 120:
            raise serializers.ValidationError({
                'duration': 'Время выполнения не может превышать 120 секунд'
            })

        # Проверяем периодичность
        if data.get('periodicity', 1) > 7:
            raise serializers.ValidationError({
                'periodicity': 'Нельзя выполнять привычку реже, чем 1 раз в 7 дней'
            })

        # Проверяем связанную привычку и вознаграждение
        related_habit = data.get('related_habit')
        reward = data.get('reward')

        if related_habit and reward:
            raise serializers.ValidationError({
                'related_habit': 'Нельзя указывать и связанную привычку, и вознаграждение',
                'reward': 'Нельзя указывать и связанную привычку, и вознаграждение'
            })

        # Проверяем, что связанная привычка - приятная
        if related_habit and not related_habit.is_pleasant:
            raise serializers.ValidationError({
                'related_habit': 'Связанная привычка должна быть приятной'
            })

        # Проверяем приятную привычку
        if data.get('is_pleasant', False):
            if related_habit:
                raise serializers.ValidationError({
                    'related_habit': 'У приятной привычки не может быть связанной привычки'
                })
            if reward:
                raise serializers.ValidationError({
                    'reward': 'У приятной привычки не может быть вознаграждения'
                })

        return data

    def create(self, validated_data):
        """При создании привычки добавляем текущего пользователя"""
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            validated_data['user'] = request.user
        return super().create(validated_data)


class PublicHabitSerializer(serializers.ModelSerializer):
    """Сериализатор для публичных привычек (только чтение)"""

    user = serializers.CharField(source='user.username')

    class Meta:
        model = Habit
        fields = [
            'id', 'user', 'place', 'time', 'action',
            'duration', 'created_at'
        ]
        read_only_fields = fields


class HabitCompletionSerializer(serializers.ModelSerializer):
    """Сериализатор для отметок о выполнении привычек"""

    class Meta:
        model = HabitCompletion
        fields = ['id', 'habit', 'date', 'completed_at']
        read_only_fields = ['date', 'completed_at']