from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Car


class RegistrationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email")


class OwnerCreationForm(UserCreationForm):
    """Практика 2.3: новые атрибуты вводятся в интерфейсе создания пользователя."""

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "birth_date",
            "passport_number",
            "home_address",
            "nationality",
        )
        widgets = {"birth_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("first_name", "last_name", "passport_number", "home_address", "nationality"):
            self.fields[name].required = True

    def save(self, commit=True):
        owner = super().save(commit=False)
        owner.is_car_owner = True
        if commit:
            owner.save()
        return owner


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ["license_plate", "brand", "model_name", "color"]

    def clean_license_plate(self):
        return self.cleaned_data["license_plate"].strip().upper()
