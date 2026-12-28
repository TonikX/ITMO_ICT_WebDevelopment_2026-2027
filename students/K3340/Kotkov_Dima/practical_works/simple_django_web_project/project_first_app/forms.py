from django.contrib.auth.forms import UserCreationForm
from django import forms
from .models import Owner, Car


class OwnerForm(UserCreationForm):
    class Meta:
        model = Owner
        fields = [
            "username",
            "first_name",
            "last_name",
            "birth",
            "passport",
            "address",
            "nationality",
        ]
        widgets = {"birth": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})}


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ["plate", "brand", "model", "color"]
