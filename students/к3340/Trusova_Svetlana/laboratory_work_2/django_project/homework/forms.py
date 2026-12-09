from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import SchoolClass, Submission, User


class RegistrationForm(UserCreationForm):
    school_class = forms.ModelChoiceField(label="Класс", queryset=SchoolClass.objects.all())

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ["username", "last_name", "first_name", "school_class"]
        widgets = {
            "last_name": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "first_name": forms.TextInput(attrs={"autocomplete": "given-name"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["first_name"].required = True
        self.fields["last_name"].required = True


class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ["answer"]
        widgets = {"answer": forms.Textarea(attrs={"rows": 8, "placeholder": "Введите ответ"})}


class GradeForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ["grade"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["grade"].required = True
