"""Формы практических работ 2.2–2.3 (ModelForm)."""

from django import forms

from .models import Car, CarOwner


class OwnerForm(forms.ModelForm):
    """Форма владельца на основе модели (практика 2.2, задание 3.1)."""

    class Meta:
        model = CarOwner
        fields = (
            'first_name', 'last_name', 'birth_date',
            'passport_number', 'home_address', 'nationality',
        )
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'birth_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'passport_number': forms.TextInput(attrs={'class': 'form-control'}),
            'home_address': forms.TextInput(attrs={'class': 'form-control'}),
            'nationality': forms.TextInput(attrs={'class': 'form-control'}),
        }


class CarForm(forms.ModelForm):
    """Форма автомобиля на основе модели (практика 2.2, задание 3.2)."""

    class Meta:
        model = Car
        fields = ('brand', 'model_name', 'state_number', 'year')
        widgets = {
            'brand': forms.Select(attrs={'class': 'form-select'}),
            'model_name': forms.TextInput(attrs={'class': 'form-control'}),
            'state_number': forms.TextInput(attrs={'class': 'form-control'}),
            'year': forms.NumberInput(attrs={'class': 'form-control'}),
        }
