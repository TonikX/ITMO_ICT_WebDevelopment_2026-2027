from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from .models import Submission

class RegisterForm(UserCreationForm):
    first_name = forms.CharField(label="Имя", max_length=150)
    last_name = forms.CharField(label="Фамилия", max_length=150)

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ["username", "first_name", "last_name", "email"]

class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ["answer"]
        widgets = {
            "answer": forms.Textarea(
                attrs={
                    "rows": 10,
                    "placeholder": "Введите решение задания…",
                }
            ),
        }
        
class GradeForm(forms.ModelForm):
    grade = forms.IntegerField(
        label="Оценка (0–10)",
        min_value=0,
        max_value=10,
        help_text="Введите целое число от 0 до 10.",
    )

    class Meta:
        model = Submission
        fields = ["grade", "feedback"]
        widgets = {
            "feedback": forms.Textarea(attrs={"rows": 5}),
        }