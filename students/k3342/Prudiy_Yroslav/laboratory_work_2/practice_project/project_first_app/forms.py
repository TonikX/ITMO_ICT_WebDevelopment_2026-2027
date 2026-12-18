from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User, Car


class OwnerCreationForm(UserCreationForm):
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
        widgets = {
            "birth_date": forms.DateInput(attrs={"type": "date"}),
        }

class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ("license_plate", "brand", "model", "color")