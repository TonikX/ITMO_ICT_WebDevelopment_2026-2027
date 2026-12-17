from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Conference, Registration, Review


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(label='Email', required=True)
    first_name = forms.CharField(label='Имя', max_length=150, required=True)
    last_name = forms.CharField(label='Фамилия', max_length=150, required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class RegistrationForm(forms.ModelForm):
    class Meta:
        model = Registration
        fields = ['talk_title', 'abstract']
        widgets = {
            'talk_title': forms.TextInput(attrs={'class': 'form-control'}),
            'abstract': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['conference_start_date', 'conference_end_date', 'rating', 'text']
        widgets = {
            'conference_start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'conference_end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'rating': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 10}),
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ConferenceForm(forms.ModelForm):
    class Meta:
        model = Conference
        fields = [
            'title',
            'topics',
            'location',
            'start_date',
            'end_date',
            'description',
            'location_description',
            'participation_terms',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'topics': forms.SelectMultiple(attrs={'class': 'form-select'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'location_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'participation_terms': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }