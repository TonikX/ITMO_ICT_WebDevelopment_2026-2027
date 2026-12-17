
from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User, Car


# Форма создания автовладельца
class CarOwnerForm(UserCreationForm):

    class Meta:
        model = User

        fields = [
            'username',
            'email',
            'name',
            'surname',
            'passport_number',
            'home_address',
            'nationality',
        ]


# Форма создания и редактирования автомобиля
class CarForm(forms.ModelForm):

    class Meta:
        model = Car

        fields = [
            'registration_number',
            'brand',
            'model',
            'color',
        ]
