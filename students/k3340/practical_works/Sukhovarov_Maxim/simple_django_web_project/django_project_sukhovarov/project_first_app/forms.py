from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import (
    UserCreationForm,
    UserChangeForm,
    AdminUserCreationForm,
)
from .models import Car

Owner = get_user_model()


class OwnerCreationForm(UserCreationForm):
    """Форма регистрации владельца с безопасным сохранением пароля."""

    class Meta(UserCreationForm.Meta):
        model = Owner
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "birth_date",
            "passport_number",
            "home_address",
            "nationality",
        )
        widgets = {
            "birth_date": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in (
            "first_name",
            "last_name",
            "passport_number",
            "home_address",
            "nationality",
        ):
            self.fields[name].required = True


class OwnerChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = Owner
        fields = "__all__"


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ("registration_number", "brand", "model", "color")
        labels = {
            "registration_number": "Госномер",
            "brand": "Марка",
            "model": "Модель",
            "color": "Цвет",
        }


class OwnerAdminCreationForm(AdminUserCreationForm):
    class Meta(AdminUserCreationForm.Meta):
        model = Owner
        fields = OwnerCreationForm.Meta.fields
