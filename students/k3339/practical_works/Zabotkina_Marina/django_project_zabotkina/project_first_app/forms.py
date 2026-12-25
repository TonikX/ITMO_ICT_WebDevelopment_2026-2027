from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CarOwner, Car


class CarOwnerForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CarOwner
        fields = (
            "username", "last_name", "first_name",
            "birth_date", "passport_number", "home_address", "nationality",
        )
        labels = {
            "birth_date": "Дата рождения",
            "passport_number": "Номер паспорта",
            "home_address": "Домашний адрес",
            "nationality": "Национальность",
        }


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ["car_number", "brand", "model", "color"]
        labels = {
            "car_number": "Госномер",
            "brand": "Марка",
            "model": "Модель",
            "color": "Цвет",
        }