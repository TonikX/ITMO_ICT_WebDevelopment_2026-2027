from django import forms
from .models import User
from django.contrib.auth.forms import UserCreationForm

class UserCreateForm(UserCreationForm):
    passport_number = forms.CharField(
        max_length=20, 
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Например: 1234 567890'})
    )
    home_address = forms.CharField(
        max_length=200, 
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Город, улица, дом, квартира'})
    )
    nationality = forms.CharField(
        max_length=50, 
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Например: Русский'})
    )

    class Meta:
        model = User
        fields = [
            'username', 
            'first_name', 
            'last_name', 
            'passport_number', 
            'home_address', 
            'nationality',
            'password1', 
            'password2'
        ]