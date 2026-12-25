from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Car, User


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ["plate_number", "brand", "model_name", "color"]

class CarOwnerForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "birth_date",
            "passport_number",
            "home_address",
            "nationality",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in ("first_name", "last_name", "passport_number", "home_address", "nationality"):
            self.fields[field].required = True
