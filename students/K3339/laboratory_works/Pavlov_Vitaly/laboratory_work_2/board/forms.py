from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Homework, Submission, User


# вешает bootstrap-класс на все поля формы, чтобы они были оформлены
class BootstrapMixin:
    def __init__(self, *args, **kwargs):
        # передаём все аргументы родительской форме как есть
        super().__init__(*args, **kwargs)
        for name in self.fields:
            self.fields[name].widget.attrs["class"] = "form-control"


class LoginForm(BootstrapMixin, AuthenticationForm):
    pass


class SignUpForm(BootstrapMixin, UserCreationForm):
    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "school_class"]


class HomeworkForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Homework
        fields = ["subject", "title", "text", "deadline", "penalty"]
        # для срока сдачи показываем календарь вместо обычного текстового поля
        widgets = {
            "deadline": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }


class SubmissionForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Submission
        fields = ["text"]
