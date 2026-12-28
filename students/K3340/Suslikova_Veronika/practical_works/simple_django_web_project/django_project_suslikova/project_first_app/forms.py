from django import forms
from django.contrib.auth.forms import UserCreationForm

from accounts.models import User
from .models import Car


class UserRegistrationForm(UserCreationForm):
    passport_number = forms.CharField(max_length=20)
    home_address = forms.CharField(widget=forms.Textarea)
    nationality = forms.CharField(max_length=100)

    class Meta:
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


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ("registration_number", "make", "model", "color")
