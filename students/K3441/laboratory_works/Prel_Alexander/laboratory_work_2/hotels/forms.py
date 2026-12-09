from django import forms
from django.utils import timezone
from .models import Booking, Review, Hotel, Room, Amenity


class RoomFilterForm(forms.Form):
    q = forms.CharField(label="Поиск по отелю и городу", required=False)
    hotel = forms.ModelChoiceField(
        label="Отель", queryset=Hotel.objects.all(), required=False, empty_label="Все отели"
    )
    room_type = forms.ChoiceField(
        label="Тип номера", choices=[("", "Любой тип")] + Room.TYPES, required=False
    )
    guests = forms.IntegerField(label="Гостей", min_value=1, max_value=20, required=False)
    max_price = forms.DecimalField(
        label="Цена до, ₽ / ночь", min_value=1, max_digits=10, decimal_places=2, required=False
    )
    amenity = forms.ModelChoiceField(
        label="Удобство", queryset=Amenity.objects.all(), required=False, empty_label="Любое"
    )
    check_in = forms.DateField(
        label="Заезд", required=False, widget=forms.DateInput(attrs={"type": "date"})
    )
    check_out = forms.DateField(
        label="Выезд", required=False, widget=forms.DateInput(attrs={"type": "date"})
    )

    def clean(self):
        data = super().clean()
        start, end = data.get("check_in"), data.get("check_out")
        if bool(start) != bool(end):
            raise forms.ValidationError("Для поиска свободных номеров укажите обе даты.")
        if start and end:
            if start < timezone.localdate():
                self.add_error("check_in", "Дата заезда не может быть в прошлом.")
            if end <= start:
                self.add_error("check_out", "Выезд должен быть позже заезда.")
        return data


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["check_in", "check_out", "guests"]
        widgets = {
            key: forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
            for key in ["check_in", "check_out"]
        }

    def clean_check_in(self):
        value = self.cleaned_data["check_in"]
        if value < timezone.localdate():
            raise forms.ValidationError("Дата заезда не может быть в прошлом.")
        return value


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["stay_start", "stay_end", "rating", "text"]
        widgets = {
            "stay_start": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "stay_end": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "text": forms.Textarea(attrs={"rows": 5}),
            "rating": forms.NumberInput(attrs={"min": 1, "max": 10}),
        }
