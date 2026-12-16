from django import forms

from .models import Booking, Review


class BookingForm(forms.ModelForm):
    seat = forms.TypedChoiceField(
        label="Место",
        coerce=int,
        error_messages={"invalid_choice": "Выберите свободное место."},
    )

    class Meta:
        model = Booking
        fields = ["seat"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        flight = self.instance.flight
        taken = set(flight.bookings.exclude(pk=self.instance.pk).values_list("seat", flat=True))
        choices = [(seat, seat) for seat in range(1, flight.capacity + 1) if seat not in taken]
        self.fields["seat"].choices = [("", "Выберите место")] + choices


class TicketForm(forms.ModelForm):
    ticket_number = forms.CharField(label="Номер билета", max_length=32)

    class Meta:
        model = Booking
        fields = ["ticket_number"]


class ReviewForm(forms.ModelForm):
    rating = forms.IntegerField(label="Оценка", min_value=1, max_value=10)

    class Meta:
        model = Review
        fields = ["rating", "text"]
        widgets = {"text": forms.Textarea(attrs={"rows": 4})}
