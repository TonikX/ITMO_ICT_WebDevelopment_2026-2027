from django import forms
from .models import Driver, Registration, Comment, Heat, RaceResult, Race
from django.utils import timezone
    
class DriverForm(forms.ModelForm):
    class Meta:
        model = Driver
        fields = (
            'full_name',
            'team',
            'car_description',
            'description',
            'experience',
            'driver_class',
        )
        labels = {
            'full_name': 'ФИО',
            'team': 'Команда',
            'car_description': 'Описание автомобиля',
            'description': 'Описание гонщика',
            'experience': 'Опыт участия в гонках (лет)',
            'driver_class': 'Класс гонщика',
        }

class RegistrationForm(forms.ModelForm):
    class Meta:
        model = Registration
        fields = ('race',)

        labels = {
            'race': 'Выберите гонку',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['race'].queryset = Race.objects.filter(
            date__gte=timezone.localdate()
        ).order_by('date')

    def clean_race(self):
        race = self.cleaned_data['race']

        if race.date < timezone.localdate():
            raise forms.ValidationError(
                'Нельзя зарегистрироваться на прошедшую гонку.'
            )

        return race

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text', 'comment_type', 'rating')

        labels = {
            'text': 'Текст комментария',
            'comment_type': 'Тип обращения',
            'rating': 'Оценка гонки (от 1 до 10)',
        }

        widgets = {
            'text': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Введите ваш комментарий...'
            }),
        }

    def __init__(self, *args, **kwargs):
        is_finished = kwargs.pop('is_finished', False)
        super().__init__(*args, **kwargs)

        if not is_finished:
            self.fields.pop('rating')
        else:
            self.fields['rating'].required = False


class HeatForm(forms.ModelForm):
    class Meta:
        model = Heat
        fields = ('number', 'start_time', 'description')

        labels = {
            'number': 'Номер заезда',
            'start_time': 'Время начала',
            'description': 'Описание заезда',
        }

        widgets = {
            'start_time': forms.TimeInput(
                attrs={'type': 'time'}
            ),
        }


class RaceResultForm(forms.ModelForm):
    class Meta:
        model = RaceResult
        fields = (
            'registration',
            'heat',
            'lap_time',
            'place',
            'result_description',
        )

        labels = {
            'registration': 'Участник',
            'heat': 'Заезд',
            'lap_time': 'Время прохождения',
            'place': 'Занятое место',
            'result_description': 'Дополнительная информация',
        }

        widgets = {
            'lap_time': forms.TextInput(
                attrs={'placeholder': '00:01:23.450'}
            ),
        }

    def __init__(self, *args, race=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['registration'].queryset = Registration.objects.none()
        self.fields['heat'].queryset = Heat.objects.none()

        if race is not None:
            self.fields['registration'].queryset = (
                Registration.objects.filter(race=race)
            )
            self.fields['heat'].queryset = Heat.objects.filter(race=race)