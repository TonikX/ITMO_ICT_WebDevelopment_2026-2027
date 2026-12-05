from django.contrib.auth.forms import UserCreationForm
from .models import CarOwner


class OwnerForm(UserCreationForm):
    class Meta:
        model = CarOwner
        fields = [
            "username",
            "first_name",
            "last_name",
            "birthday",
            "passport",
            "home_address",
            "nationality",
        ]
