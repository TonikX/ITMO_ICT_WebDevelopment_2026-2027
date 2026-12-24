from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Reservation, FlightReview
class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150, label='Имя')
    last_name = forms.CharField(max_length=150, label='Фамилия')

    class Meta:
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
            'password1',
            'password2',
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

        self.fields['password1'].help_text = ''
        self.fields['password2'].help_text = ''


SEAT_NUMBERS = [
    f'{row}{seat}'
    for row in range(1, 21)
    for seat in 'ABCDEF'
]

class ReservationForm(forms.Form):
    seat_number = forms.ChoiceField(
        label='Выберите место',
        choices=[],
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    def __init__(self, *args, flight, reservation=None, **kwargs):
        self.flight = flight
        self.reservation = reservation

        super().__init__(*args, **kwargs)

        occupied = Reservation.objects.filter(flight=flight)

        # При редактировании не считаем собственное место занятым
        if reservation:
            occupied = occupied.exclude(pk=reservation.pk)

        occupied_seats = occupied.values_list('seat_number', flat=True)

        self.fields['seat_number'].choices = [
            (seat, seat)
            for seat in SEAT_NUMBERS
            if seat not in occupied_seats
        ]

    def clean_seat_number(self):
        seat = self.cleaned_data['seat_number']

        occupied = Reservation.objects.filter(
            flight=self.flight,
            seat_number=seat
        )

        if self.reservation:
            occupied = occupied.exclude(pk=self.reservation.pk)

        if occupied.exists():
            raise forms.ValidationError('Это место уже занято.')

        return seat


class FlightReviewForm(forms.ModelForm):
    flight_date = forms.DateField(
        label='Дата рейса',
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )

    text = forms.CharField(
        label='Текст отзыва',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Поделитесь впечатлениями о рейсе...'
        })
    )

    rating = forms.IntegerField(
        label='Оценка от 1 до 10',
        min_value=1,
        max_value=10,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': 1,
            'max': 10
        })
    )

    class Meta:
        model = FlightReview
        fields = ['flight_date', 'text', 'rating']
