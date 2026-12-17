from django import forms

from .models import CarOwner


class OwnerForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, label='Пароль')

    class Meta:
        model = CarOwner
        fields = ['username', 'password', 'first_name', 'last_name',
                  'birth_date', 'passport_number', 'home_address', 'nationality']
        widgets = {'birth_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d')}

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user