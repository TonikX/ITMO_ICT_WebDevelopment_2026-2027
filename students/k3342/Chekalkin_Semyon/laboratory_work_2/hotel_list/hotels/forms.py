from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.utils import timezone

from .models import Reservation, User


class BootstrapFormMixin:
    """Добавляет полям формы CSS-классы Bootstrap:
    выпадающим спискам 'form-select', остальным 'form-control'."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'


class SignUpForm(BootstrapFormMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
            'birth_date',
            'id_number',
        )
        widgets = {
            # type="date"- календарь вместо текстового поля
            'birth_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }


class LoginForm(BootstrapFormMixin, AuthenticationForm):
    pass


class ReservationForm(BootstrapFormMixin, forms.ModelForm):
    """Бронирование. Пользователь и статус в форму НЕ входят:
    пользователя подставляет view из request.user, статус по умолчанию 'booked'."""

    class Meta:
        model = Reservation
        fields = ['room', 'check_in_date', 'check_out_date']
        widgets = {
            'check_in_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'check_out_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def __init__(self, *args, room_type=None, **kwargs):
        # room_type передаёт view через get_form_kwargs()
        super().__init__(*args, **kwargs)
        if room_type is not None:
            # в списке только номера выбранного типа (а не все номера всех отелей)
            self.fields['room'].queryset = room_type.rooms.all()
        self.fields['room'].empty_label = 'Выберите номер'

    def clean_check_in_date(self):
        # Проверка только для формы на сайте: в админке можно вносить прошлые проживания.
        check_in = self.cleaned_data['check_in_date']
        if check_in < timezone.localdate():
            raise forms.ValidationError('Дата заезда не может быть в прошлом.')
        return check_in
