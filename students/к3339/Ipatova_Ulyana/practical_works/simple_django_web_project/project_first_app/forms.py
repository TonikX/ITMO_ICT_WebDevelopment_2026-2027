from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Car


class OwnerCreationForm(UserCreationForm):
    last_name = forms.CharField(label='Фамилия', max_length=150)
    first_name = forms.CharField(label='Имя', max_length=150)
    birth_date = forms.DateTimeField(
        label='Дата рождения',
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')
    )
    passport_number = forms.CharField(label='Номер паспорта', max_length=20)
    address = forms.CharField(label='Домашний адрес', max_length=255)
    nationality = forms.CharField(label='Национальность', max_length=100)

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = [
            'username', 'last_name', 'first_name', 'birth_date',
            'passport_number', 'address', 'nationality',
        ]
        labels = {'username': 'Логин'}


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ['plate_number', 'brand', 'model', 'color']
        labels = {
            'plate_number': 'Государственный номер',
            'brand': 'Марка',
            'model': 'Модель',
            'color': 'Цвет',
        }
