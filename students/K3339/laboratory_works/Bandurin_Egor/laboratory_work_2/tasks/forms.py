from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Submission, Task, User


class SignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ["username", "first_name", "last_name", "school_class"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("first_name", "last_name", "school_class"):
            self.fields[name].required = True


class TaskForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and self.instance.submissions.exists():
            for name in ("school_class", "issued_at", "due_at", "late_penalty"):
                self.fields[name].disabled = True
                self.fields[name].help_text = "Зафиксировано после первого ответа."

    class Meta:
        model = Task
        fields = ["title", "subject", "school_class", "issued_at", "due_at", "text", "late_penalty", "penalty_note"]
        widgets = {
            "issued_at": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
            "due_at": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
            "text": forms.Textarea(attrs={"rows": 7}),
            "penalty_note": forms.Textarea(attrs={"rows": 2}),
        }


class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ["answer"]
        widgets = {"answer": forms.Textarea(attrs={"rows": 9, "placeholder": "Напишите решение и поясните ход работы"})}


class GradeForm(forms.ModelForm):
    mark = forms.TypedChoiceField(label="Оценка до штрафа", choices=[("", "Выберите оценку"), (5, "5, отлично"), (4, "4, хорошо"), (3, "3, удовлетворительно"), (2, "2, неудовлетворительно")], coerce=int)

    class Meta:
        model = Submission
        fields = ["mark", "feedback"]
        widgets = {"feedback": forms.Textarea(attrs={"rows": 4})}
