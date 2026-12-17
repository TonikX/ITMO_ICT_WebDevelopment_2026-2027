from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Flight, Reservation, Review


class SignUpForm(UserCreationForm):
    first_name = forms.CharField(label="Имя", max_length=150)
    last_name = forms.CharField(label="Фамилия", max_length=150)

    class Meta(UserCreationForm.Meta):
        fields = ("username", "first_name", "last_name")


class FlightFilterForm(forms.Form):
    q = forms.CharField(label="Поиск", max_length=100, required=False, widget=forms.TextInput(
        attrs={"placeholder": "Рейс, авиакомпания, аэропорт"}
    ))
    direction = forms.ChoiceField(label="Тип", choices=[("", "Все рейсы"), *Flight.Direction.choices], required=False)
    date = forms.DateField(label="Дата", required=False, widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))


class SeatForm(forms.Form):
    seat = forms.TypedChoiceField(label="Место", coerce=int, empty_value=None)

    def __init__(self, *args, available_seats, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["seat"].choices = [(seat, str(seat)) for seat in available_seats]


class ReservationAdminForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = "__all__"

    def clean(self):
        data = super().clean()
        if data.get("checked_in") and not data.get("ticket_number"):
            self.add_error("ticket_number", "Введите номер билета для регистрации пассажира.")
        if data.get("flight"):
            reservations = data["flight"].reservations.exclude(pk=self.instance.pk)
            if data.get("seat") and reservations.filter(seat=data["seat"]).exists():
                self.add_error("seat", "Это место уже занято.")
            if data.get("passenger") and reservations.filter(passenger=data["passenger"]).exists():
                self.add_error("passenger", "У пассажира уже есть бронь на этот рейс.")
        return data


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ("rating", "text")
        widgets = {"text": forms.Textarea(attrs={"rows": 4})}
