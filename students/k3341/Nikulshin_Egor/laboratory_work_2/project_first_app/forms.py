from django import forms
from django.contrib.auth import get_user_model

from .models import Owner

User = get_user_model()


class OwnerForm(forms.ModelForm):
    user = forms.ModelChoiceField(
        queryset=User.objects.all(),
        label='Пользователь'
    )

    class Meta:
        model = Owner
        fields = ['user']