from django import forms
from .models import Submission


class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ["text"]


class GradeForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ["grade"]
