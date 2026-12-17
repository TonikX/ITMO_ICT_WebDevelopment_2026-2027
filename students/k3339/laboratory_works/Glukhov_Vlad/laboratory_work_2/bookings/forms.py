from django import forms
from django.contrib.auth.forms import UserCreationForm

from project_first_app.models import User

from .models import Reservation, Review


class SignupForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email")


class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ("start", "end")
        widgets = {field: forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}) for field in fields}

    def clean(self):
        data = super().clean()
        start = data.get("start")
        end = data.get("end")
        if not start or not end:
            return data
        if start >= end:
            self.add_error("end", "Дата выезда должна быть позже даты заезда.")
        return data

    def check_availability(self):
        overlapping = Reservation.objects.filter(
            room=self.instance.room, start__lt=self.cleaned_data["end"], end__gt=self.cleaned_data["start"],
        ).exclude(pk=self.instance.pk).exclude(status=Reservation.Status.CHECKED_OUT)
        if overlapping.exists():
            self.add_error(None, "Номер уже занят в выбранные даты.")
            return False
        return True


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ("rating", "text")
