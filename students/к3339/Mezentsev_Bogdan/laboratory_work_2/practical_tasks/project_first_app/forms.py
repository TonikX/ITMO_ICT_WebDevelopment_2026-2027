from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CarOwner


class CarOwnerCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CarOwner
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
            "birth_date": forms.DateInput(attrs={"type": "date"}),
        }