from django.urls import path
from . import views

urlpatterns = [
    path("", views.CarListView.as_view(), name="car_list"),
    path("cars/<int:pk>/", views.CarDetailView.as_view(), name="car_detail"),
    path("cars/add/", views.CarCreateView.as_view(), name="car_create"),
    path("cars/<int:pk>/edit/", views.CarUpdateView.as_view(), name="car_update"),
    path("cars/<int:pk>/delete/", views.CarDeleteView.as_view(), name="car_delete"),
    path("ownership/add/", views.OwnershipCreateView.as_view(), name="ownership_create"),
    path("owners/", views.owner_list, name="owner_list"),
    path("owners/<int:pk>/", views.owner_detail, name="owner_detail"),
    path("register/", views.register, name="register"),
    path("login/", views.CustomLoginView.as_view(), name="login"),
    path("logout/", views.CustomLogoutView.as_view(), name="logout"),
]
