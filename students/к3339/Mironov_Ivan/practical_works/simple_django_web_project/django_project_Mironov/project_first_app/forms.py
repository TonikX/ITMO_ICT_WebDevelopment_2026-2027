from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import CarOwner


class CarOwnerForm(UserCreationForm):
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput,
        strip=False,
        help_text=''
    )
    class Meta(UserCreationForm.Meta):
        model = CarOwner
        fields = (
            'username',
            'email',
            'first_name',
            'last_name',
            'birth_date',
            'passport_number',
            'home_address',
            'nationality',
        )


class CarOwnerChangeForm(UserChangeForm):
    class Meta:
        model = CarOwner
        fields = '__all__'