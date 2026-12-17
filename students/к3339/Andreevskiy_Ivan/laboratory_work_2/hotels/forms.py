from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

from .models import Booking, Review


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label='Электронная почта'
    )

    class Meta:
        model = get_user_model()
        fields = ['username', 'email', 'password1', 'password2']


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['check_in', 'check_out']

        widgets = {
            'check_in': forms.DateInput(attrs={'type': 'date'}),
            'check_out': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        check_in = cleaned_data.get('check_in')
        check_out = cleaned_data.get('check_out')

        if check_in and check_out and check_in >= check_out:
            raise forms.ValidationError(
                'Дата выезда должна быть позже даты заезда.'
            )

        return cleaned_data


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['stay_start', 'stay_end', 'comment', 'rating']

        widgets = {
            'stay_start': forms.DateInput(attrs={'type': 'date'}),
            'stay_end': forms.DateInput(attrs={'type': 'date'}),
            'comment': forms.Textarea(attrs={'rows': 4}),
            'rating': forms.NumberInput(attrs={
                'min': 1,
                'max': 10
            }),
        }

    def clean_rating(self):
        rating = self.cleaned_data['rating']

        if not 1 <= rating <= 10:
            raise forms.ValidationError(
                'Оценка должна быть от 1 до 10.'
            )

        return rating