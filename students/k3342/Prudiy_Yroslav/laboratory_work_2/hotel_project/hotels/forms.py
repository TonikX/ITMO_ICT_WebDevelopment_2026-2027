from django import forms
from django.utils import timezone

from .models import Reservation, Review


class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ("check_in_date", "check_out_date", "guests_count")
        widgets = {
            "check_in_date": forms.DateInput(
                attrs={"type": "date", "class": "form-control"},
                format="%Y-%m-%d",
            ),
            "check_out_date": forms.DateInput(
                attrs={"type": "date", "class": "form-control"},
                format="%Y-%m-%d",
            ),
            "guests_count": forms.NumberInput(
                attrs={"class": "form-control", "min": 1},
            ),
        }

    def __init__(self, *args, room_type=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.room_type = room_type
        self.fields["check_in_date"].input_formats = ["%Y-%m-%d"]
        self.fields["check_out_date"].input_formats = ["%Y-%m-%d"]

    def clean(self):
        cleaned_data = super().clean()
        check_in = cleaned_data.get("check_in_date")
        check_out = cleaned_data.get("check_out_date")
        guests_count = cleaned_data.get("guests_count")

        if check_in and check_in < timezone.localdate():
            self.add_error(
                "check_in_date",
                "Дата заезда не может быть в прошлом.",
            )
        if check_in and check_out and check_out <= check_in:
            self.add_error(
                "check_out_date",
                "Дата выезда должна быть позже даты заезда.",
            )
        if (
            self.room_type
            and guests_count
            and guests_count > self.room_type.capacity
        ):
            self.add_error(
                "guests_count",
                "Количество гостей превышает вместимость номера.",
            )
        return cleaned_data


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ("rating", "text")
        widgets = {
            "rating": forms.NumberInput(
                attrs={"class": "form-control", "min": 1, "max": 10},
            ),
            "text": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 5,
                    "placeholder": "Расскажите о проживании",
                },
            ),
        }
