from django import forms
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from .models import Car, Owner


class OwnerForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Owner
        fields = ["username", "last_name", "first_name", "birth_date", "passport_number", "home_address", "nationality"]
        widgets = {
            "birth_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("passport_number", "home_address", "nationality"):
            self.fields[name].required = True


class OwnerChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = Owner
        fields = "__all__"


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ["registration_number", "brand", "model", "color"]
