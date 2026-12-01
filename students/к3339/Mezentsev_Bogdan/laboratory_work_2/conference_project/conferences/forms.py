from django import forms

from .models import PresentationRegistration, Review


class PresentationRegistrationForm(forms.ModelForm):
    class Meta:
        model = PresentationRegistration
        fields = ("presentation_title",)


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ("text", "rating")
        widgets = {
            "text": forms.Textarea(attrs={"rows": 4}),
            "rating": forms.NumberInput(attrs={"min": 1, "max": 10}),
        }
