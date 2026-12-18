from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Car, Ownership, User

class UserRegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "passport_number",
            "home_address",
            "nationality",
        )

class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ["brand", "model_name", "year", "registration_number", "vin", "color"]
        widgets = {"year": forms.NumberInput(attrs={"min": 1900, "max": 2100})}

class OwnershipForm(forms.ModelForm):
    class Meta:
        model = Ownership
        fields = ["owner", "car", "start_date", "end_date"]
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }
