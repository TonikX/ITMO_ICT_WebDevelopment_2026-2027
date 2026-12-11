from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import CarOwner, Car

class CarOwnerForm(UserCreationForm):
    birth_date = forms.DateTimeField(
        label="Дата рождения",
        required=False,
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local"},
            format="%Y-%m-%dT%H:%M",
        ),
    )
    
    class Meta(UserCreationForm.Meta):
        model = CarOwner
        fields = [
            "username",
            "last_name",
            "first_name",
            "birth_date",
            "passport_number",
            "home_address",
            "nationality",
        ]

        labels = {
            "username": "Логин",
        }

        widgets = {
            "birth_date": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M",
                attrs={"type": "datetime-local"},
            ),
        }

class CarOwnerChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = CarOwner
        fields = "__all__"

class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ["license_plate", "brand", "model", "color"]

        labels = {
            "license_plate": "Госномер",
            "brand": "Марка",
            "model": "Модель",
            "color": "Цвет",
        }