from django import forms

from .models import Booking, Building, Feature


class RoomFilter(forms.Form):
    q = forms.CharField(label="Поиск", required=False, max_length=100)
    building = forms.ModelChoiceField(
        label="Корпус", queryset=Building.objects.all(), required=False, empty_label="Все"
    )
    feature = forms.ModelChoiceField(
        label="Оснащение", queryset=Feature.objects.all(), required=False, empty_label="Любое"
    )
    seats = forms.IntegerField(label="Минимум мест", required=False, min_value=1, max_value=500)


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["room", "day", "slot", "purpose"]
        widgets = {"day": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"})}

    def clean_day(self):
        day = self.cleaned_data["day"]
        Booking.validate_day(day)
        return day
