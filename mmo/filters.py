from django_filters import FilterSet, CharFilter, ModelChoiceFilter
from django import forms
from .models import Category, Advertisement


class AdvertisementFilter(FilterSet):
    title = CharFilter(
        field_name='title',
        lookup_expr='icontains',
        label='Заголовок',
        widget=forms.TextInput(attrs={
            'placeholder': 'Поиск по заголовку',
            'class': 'form-control',
            'style': 'font-size: 14px'
        })
    )

    category = ModelChoiceFilter(
        field_name='category',
        queryset=Category.objects.all(),
        label='Класс',
        empty_label='Все классы',
        widget=forms.Select(attrs={
            'class': 'form-control',
            'style': 'font-size: 14px'
        })
    )

    class Meta:
        model = Advertisement
        fields = []