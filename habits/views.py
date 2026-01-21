from rest_framework import viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404

from .models import Habit, HabitCompletion
from .serializers import HabitSerializer, PublicHabitSerializer, HabitCompletionSerializer
from .permissions import IsOwner
from .filters import HabitFilter


class HabitViewSet(viewsets.ModelViewSet):
    """ViewSet для привычек текущего пользователя"""

    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated, IsOwner]
    filter_backends = [DjangoFilterBackend]
    filterset_class = HabitFilter

    def get_queryset(self):
        """Возвращаем только привычки текущего пользователя"""
        return Habit.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """Сохраняем владельца привычки"""
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Отметить привычку как выполненную сегодня"""
        habit = self.get_object()

        # Создаем запись о выполнении
        completion, created = HabitCompletion.objects.get_or_create(
            habit=habit,
            date=timezone.now().date()
        )

        if created:
            return Response(
                {'status': 'Привычка отмечена как выполненная'},
                status=status.HTTP_201_CREATED
            )
        else:
            return Response(
                {'status': 'Привычка уже была выполнена сегодня'},
                status=status.HTTP_200_OK
            )


class PublicHabitViewSet(mixins.ListModelMixin,
                         mixins.RetrieveModelMixin,
                         viewsets.GenericViewSet):
    """ViewSet для публичных привычек (только чтение)"""

    queryset = Habit.objects.filter(is_public=True)
    serializer_class = PublicHabitSerializer
    permission_classes = [AllowAny]
    pagination_class = None  # Без пагинации для публичного списка

    @action(detail=False, methods=['get'])
    def popular(self, request):
        """Популярные привычки"""
        habits = Habit.objects.filter(is_public=True).order_by('-created_at')[:10]
        serializer = self.get_serializer(habits, many=True)
        return Response(serializer.data)