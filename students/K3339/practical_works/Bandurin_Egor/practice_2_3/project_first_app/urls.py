from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="owner_list", permanent=False)),
    path("owners/", views.owner_list, name="owner_list"),
    path("owners/add/", views.owner_create, name="owner_create"),
    path("login/", LoginView.as_view(template_name="model_form.html", extra_context={
        "page_title": "Вход", "submit_label": "Войти", "cancel_url": "/owners/",
    }), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("owner/<int:owner_id>/", views.owner_detail, name="owner_detail"),
    path("cars/", views.CarListView.as_view(), name="car_list"),
    path("cars/add/", views.CarCreateView.as_view(), name="car_create"),
    path("cars/<int:pk>/", views.CarDetailView.as_view(), name="car_detail"),
    path("cars/<int:pk>/edit/", views.CarUpdateView.as_view(), name="car_update"),
    path("cars/<int:pk>/delete/", views.CarDeleteView.as_view(), name="car_delete"),
]
