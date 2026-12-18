from django import forms
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from .models import Car, CarOwner


class OwnerForm(UserCreationForm):
    birth_date = forms.DateField(
        label="Дата рождения", widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        input_formats=["%Y-%m-%d"],
    )

    class Meta(UserCreationForm.Meta):
        model = CarOwner
        fields = (
            "username", "last_name", "first_name", "birth_date",
            "passport_number", "home_address", "nationality",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("first_name", "last_name", "passport_number", "home_address", "nationality"):
            self.fields[name].required = True


class OwnerChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = CarOwner


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ("license_plate", "brand", "model", "color")
