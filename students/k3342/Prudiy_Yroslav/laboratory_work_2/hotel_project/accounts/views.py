from django.contrib import messages
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import UserLoginForm, UserRegistrationForm


class RegisterView(CreateView):
    form_class = UserRegistrationForm
    template_name = "accounts/register.jinja2"
    success_url = reverse_lazy("accounts:login")

    def form_valid(self, form):
        messages.success(
            self.request,
            "Регистрация завершена. Теперь войдите в аккаунт.",
        )
        return super().form_valid(form)


class UserLoginView(LoginView):
    authentication_form = UserLoginForm
    template_name = "accounts/login.jinja2"


class UserLogoutView(LogoutView):
    next_page = reverse_lazy("hotels:hotel_list")