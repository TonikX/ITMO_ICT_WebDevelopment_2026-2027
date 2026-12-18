from django import forms
from .models import Registration, Comment


class RegistrationForm(forms.ModelForm):
    def __init__(self, *args, race, owner, **kwargs):
        super().__init__(*args, **kwargs)
        self.race, self.owner = race, owner

    class Meta:
        model = Registration
        fields = [
            "full_name",
            "team",
            "car_description",
            "bio",
            "experience",
            "car_class",
        ]
        widgets = {"bio": forms.Textarea(attrs={"rows": 4})}

    def clean_full_name(self):
        name = " ".join(self.cleaned_data["full_name"].split())
        if not name:
            raise forms.ValidationError("Укажите ФИО.")
        if (
            Registration.objects.filter(
                race=self.race, owner=self.owner, full_name=name
            )
            .exclude(pk=self.instance.pk)
            .exists()
        ):
            raise forms.ValidationError(
                "Такой гонщик уже зарегистрирован вами на эту гонку."
            )
        return name


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["run_date", "kind", "rating", "text"]
        widgets = {
            "run_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "text": forms.Textarea(attrs={"rows": 4}),
            "rating": forms.NumberInput(attrs={"min": 1, "max": 10}),
        }
