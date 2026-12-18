"""Формы приложения tours.

Здесь две группы форм:
  * формы на основе ModelForm (Form) — бронирование и отзыв;
  * формы регистрации пользователя с дополнительными полями.
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Reservation, Review, User


class RegisterForm(UserCreationForm):
    """Регистрация пользователя с дополнительными атрибутами.

    Наследуемся от UserCreationForm (там уже есть проверка пароля),
    но подменяем модель на расширенную и добавляем свои поля.
    """

    class Meta:
        model = User
        fields = (
            'username', 'first_name', 'last_name', 'email',
            'passport_number', 'home_address', 'nationality',
        )
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'passport_number': forms.TextInput(attrs={'class': 'form-control'}),
            'home_address': forms.TextInput(attrs={'class': 'form-control'}),
            'nationality': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Стандартные поля пароля тоже получают bootstrap-классы.
        for name in ('password1', 'password2'):
            self.fields[name].widget.attrs['class'] = 'form-control'


class ReservationForm(forms.ModelForm):
    """Бронирование тура. Пользователь подставляется во view, не в форме."""

    class Meta:
        model = Reservation
        fields = ('people_count',)
        widgets = {
            'people_count': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'max': 20,
            }),
        }

    def __init__(self, *args, tour=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.tour = tour

    def clean_people_count(self):
        count = self.cleaned_data['people_count']
        if count < 1:
            raise forms.ValidationError('Количество туристов должно быть не меньше 1.')
        return count


class ReviewForm(forms.ModelForm):
    """Отзыв к туру: дата тура, текст, тип комментария, рейтинг 1–10."""

    class Meta:
        model = Review
        fields = ('tour_date', 'text', 'comment_type', 'rating')
        widgets = {
            'tour_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Поделитесь впечатлениями о туре',
            }),
            'comment_type': forms.Select(attrs={'class': 'form-select'}),
            'rating': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'max': 10,
            }),
        }
        help_texts = {
            'rating': 'Поставьте оценку от 1 до 10',
        }
