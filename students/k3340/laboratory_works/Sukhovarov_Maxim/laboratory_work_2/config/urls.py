from django.contrib import admin
from django.urls import include, path
from django.contrib.auth import views as auth_views
from racing import views

admin.site.site_header = "RaceBoard • Управление фестивалем"
admin.site.site_title = "RaceBoard Admin"
admin.site.index_title = "Гонки, участники и результаты"
urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/login/", auth_views.LoginView.as_view(), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("accounts/signup/", views.signup, name="signup"),
    path("", include("racing.urls")),
]
