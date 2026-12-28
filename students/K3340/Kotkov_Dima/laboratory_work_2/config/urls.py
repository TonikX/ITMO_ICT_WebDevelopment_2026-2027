from django.contrib import admin
from django.urls import path
from racing import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.calendar, name="home"),
    path("signup/", views.signup, name="signup"),
    path("login/", views.signin, name="login"),
    path("logout/", views.signout, name="logout"),
    path("mine/", views.mine, name="mine"),
    path("race/<int:pk>/", views.race, name="race"),
    path("race/<int:pk>/enter/", views.enter, name="enter"),
    path("entry/<int:pk>/edit/", views.edit, name="edit"),
    path("entry/<int:pk>/delete/", views.delete, name="delete"),
    path("entry/<int:pk>/result/", views.result, name="result"),
    path("result/<int:result_id>/edit/", views.result, name="update_result"),
]
