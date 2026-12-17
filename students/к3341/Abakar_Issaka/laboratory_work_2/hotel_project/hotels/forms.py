from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Reservation, Review

User = get_user_model()


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(label='Имя', max_length=150)
    last_name = forms.CharField(label='Фамилия', max_length=150)
    email = forms.EmailField(label='Email')

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')


class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ('check_in', 'check_out', 'guests')
        widgets = {
            'check_in': forms.DateInput(attrs={'type': 'date'}),
            'check_out': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, room, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.room = room
        if user.is_authenticated:
            self.instance.user = user
        self.fields['guests'].widget.attrs.update({'min': 1, 'max': room.capacity})

    def clean_check_in(self):
        day = self.cleaned_data['check_in']
        if day < timezone.localdate():
            raise ValidationError('Дата заезда не может быть в прошлом.')
        return day


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ('stay_from', 'stay_to', 'rating', 'text')
        widgets = {
            'stay_from': forms.DateInput(attrs={'type': 'date'}),
            'stay_to': forms.DateInput(attrs={'type': 'date'}),
            'rating': forms.NumberInput(attrs={'min': 1, 'max': 10}),
            'text': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, room, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.room = room
        if user.is_authenticated:
            self.instance.author = user

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get('stay_from')
        end = cleaned.get('stay_to')
        if start and end:
            if end < start:
                raise ValidationError('Дата окончания проживания не может быть раньше даты начала.')
            if end > timezone.localdate():
                raise ValidationError('Период проживания не может быть в будущем.')
        return cleaned