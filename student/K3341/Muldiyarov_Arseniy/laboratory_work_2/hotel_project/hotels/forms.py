from datetime import date

from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User, Reservation, Review


class BootstrapMixin:
    # чтобы не прописывать класс form-control каждому полю руками
    def add_classes(self):
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'


class RegisterForm(BootstrapMixin, UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'phone', 'birth_date', 'passport')
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True
        self.add_classes()


class ReservationForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ('date_from', 'date_to', 'guests_count')
        widgets = {
            'date_from': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'date_to': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.add_classes()
        self.fields['guests_count'].widget.attrs['min'] = 1

    def clean_date_from(self):
        d = self.cleaned_data['date_from']
        if d < date.today():
            raise forms.ValidationError('Нельзя забронировать номер на прошедшую дату')
        return d

    def clean_guests_count(self):
        cnt = self.cleaned_data['guests_count']
        room = self.instance.room
        if cnt < 1:
            raise forms.ValidationError('Должен быть хотя бы один гость')
        if cnt > room.room_type.capacity:
            raise forms.ValidationError(f'В этом номере максимум {room.room_type.capacity} гост.')
        return cnt


class ReviewForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Review
        fields = ('stay_from', 'stay_to', 'rating', 'text')
        widgets = {
            'stay_from': forms.DateInput(attrs={'type': 'date'}),
            'stay_to': forms.DateInput(attrs={'type': 'date'}),
            'text': forms.Textarea(attrs={'rows': 4}),
            'rating': forms.NumberInput(attrs={'min': 1, 'max': 10}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.add_classes()
