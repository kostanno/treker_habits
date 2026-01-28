import django_filters
from .models import Habit


class HabitFilter(django_filters.FilterSet):
    """Фильтр для привычек"""

    is_pleasant = django_filters.BooleanFilter()
    is_public = django_filters.BooleanFilter()

    place = django_filters.CharFilter(lookup_expr='icontains')
    action = django_filters.CharFilter(lookup_expr='icontains')

    created_after = django_filters.DateFilter(
        field_name='created_at',
        lookup_expr='gte'
    )
    created_before = django_filters.DateFilter(
        field_name='created_at',
        lookup_expr='lte'
    )

    class Meta:
        model = Habit
        fields = [
            'is_pleasant',
            'is_public',
            'place',
            'action',
            'periodicity'
        ]