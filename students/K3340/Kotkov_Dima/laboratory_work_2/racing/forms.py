from django.forms import ModelForm
from .models import Entry, Result, Review


class EntryForm(ModelForm):
    class Meta:
        model = Entry
        fields = ["name", "team", "car", "bio", "experience", "category"]


class ResultForm(ModelForm):
    class Meta:
        model = Result
        fields = ["heat", "seconds", "place"]


class ReviewForm(ModelForm):
    class Meta:
        model = Review
        fields = ["kind", "rating", "text"]
