from django import forms

from .models import Car, Owner


class OwnerForm(forms.ModelForm):
    class Meta:
        model = Owner
        fields = ["last_name", "first_name", "birth_date"]
        widgets = {
            "birth_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ["registration_number", "brand", "model", "color"]
