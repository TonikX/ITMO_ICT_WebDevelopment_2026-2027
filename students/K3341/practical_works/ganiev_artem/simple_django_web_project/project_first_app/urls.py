from django.urls import path

from . import views


urlpatterns = [
    path("", views.CarList.as_view(), name="car-list"),
    path("owners/", views.owner_list, name="owner-list"),
    path("owners/add/", views.owner_create, name="owner-create"),
    path("owners/<int:pk>/", views.owner_detail, name="owner-detail"),
    path("cars/add/", views.CarCreate.as_view(), name="car-create"),
    path("cars/<int:pk>/", views.CarDetail.as_view(), name="car-detail"),
    path("cars/<int:pk>/edit/", views.CarUpdate.as_view(), name="car-update"),
    path("cars/<int:pk>/delete/", views.CarDelete.as_view(), name="car-delete"),
]
