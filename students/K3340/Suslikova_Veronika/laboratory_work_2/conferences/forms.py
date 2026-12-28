from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import ConferenceReview, SpeakerRegistration


class SignUpForm(UserCreationForm):
    email = forms.EmailField(label="Электронная почта")
    first_name = forms.CharField(label="Имя", max_length=150)
    last_name = forms.CharField(label="Фамилия", max_length=150)

    class Meta(UserCreationForm.Meta):
        fields = ("username", "first_name", "last_name", "email")


class SpeakerRegistrationForm(forms.ModelForm):
    class Meta:
        model = SpeakerRegistration
        fields = ("paper_title", "abstract", "affiliation")
        widgets = {
            "abstract": forms.Textarea(attrs={"rows": 6}),
        }


class ConferenceReviewForm(forms.ModelForm):
    class Meta:
        model = ConferenceReview
        fields = ("text", "rating")
        widgets = {
            "text": forms.Textarea(attrs={"rows": 5}),
            "rating": forms.Select(
                choices=[(value, value) for value in range(1, 11)]
            ),
        }
