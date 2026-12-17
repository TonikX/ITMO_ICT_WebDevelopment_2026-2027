from django import forms
from django.contrib.auth.models import User
from .models import Reservation, Review, Tour


class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(
        label="Пароль", min_length=4,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Минимум 4 символа'})
    )
    password_confirm = forms.CharField(
        label="Подтверждение пароля",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Повторите пароль'})
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Логин'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'name@example.com'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Имя'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Фамилия'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password')
        p2 = cleaned_data.get('password_confirm')
        if p1 and p2 and p1 != p2:
            self.add_error('password_confirm', 'Пароли не совпадают!')
        return cleaned_data


class ReservationForm(forms.ModelForm):
    seats = forms.IntegerField(
        label="Количество туристов", min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
    )

    class Meta:
        model = Reservation
        fields = ('seats', 'customer_phone', 'notes')
        widgets = {
            'customer_phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+7 (999) 000-00-00'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Пожелания по питанию, размещению, трансферу...'}),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ('rating', 'text')
        widgets = {
            'rating': forms.Select(
                choices=[(i, f"{i} / 10") for i in range(10, 0, -1)],
                attrs={'class': 'form-select'}
            ),
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Поделитесь впечатлениями от поездки и сервиса турагентства...'}),
        }


class TourForm(forms.ModelForm):
    class Meta:
        model = Tour
        fields = ('title', 'agency', 'country', 'city', 'description', 'start_date', 'end_date', 'price', 'payment_terms', 'capacity', 'image_url')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'agency': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.TextInput(attrs={'class': 'form-control'}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'start_date': forms.DateInput(format='%Y-%m-%d', attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(format='%Y-%m-%d', attrs={'class': 'form-control', 'type': 'date'}),
            'price': forms.NumberInput(attrs={'class': 'form-control'}),
            'payment_terms': forms.TextInput(attrs={'class': 'form-control'}),
            'capacity': forms.NumberInput(attrs={'class': 'form-control'}),
            'image_url': forms.URLInput(attrs={'class': 'form-control'}),
        }
