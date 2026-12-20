from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Car, Owner


class OwnerCreationForm(UserCreationForm):
    class Meta:
        model = Owner
        fields = (
            "username", "first_name", "last_name", "birth_date",
            "passport_number", "home_address", "nationality",
        )
        widgets = {"birth_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")}

    def __init__(self, *args, require_profile=True, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in ("passport_number", "home_address", "nationality"):
            self.fields[field_name].required = require_profile


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ("registration_number", "make", "model", "color")
