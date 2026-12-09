from django.contrib.auth.views import LoginView
from django.urls import path

from . import views

app_name = "practice"
urlpatterns = [
    path("login/", LoginView.as_view(
        template_name="practice/login.html", template_engine="jinja2", redirect_authenticated_user=True
    ), name="login"),
    path("logout/", views.sign_out, name="logout"),
    path("owners/", views.owners, name="owners"),
    path("owners/<int:pk>/", views.owner_detail, name="owner_detail"),
]
