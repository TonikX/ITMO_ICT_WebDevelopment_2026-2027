from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Car, CarOwner


class OwnerForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CarOwner
        fields = ("username", "last_name", "first_name")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("first_name", "last_name"):
            self.fields[name].required = True


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ("license_plate", "brand", "model", "color")
