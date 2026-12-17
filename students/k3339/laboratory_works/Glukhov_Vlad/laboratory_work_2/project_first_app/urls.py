from django.urls import path

from . import views

urlpatterns = [
    path("", views.owners, name="practice-owners"),
    path("owner/new/", views.owner_create, name="practice-owner-create"),
    path("owner/<int:pk>/", views.owners, name="practice-owner"),
    path("user/new/", views.user_create, name="practice-user-create"),
    path("cars/", views.Cars.as_view(), name="practice-cars"),
    path("cars/new/", views.CarCreate.as_view(), name="practice-car-create"),
    path("cars/<int:pk>/", views.CarDetail.as_view(), name="practice-car"),
    path("cars/<int:pk>/edit/", views.CarUpdate.as_view(), name="practice-car-update"),
    path("cars/<int:pk>/delete/", views.CarDelete.as_view(), name="practice-car-delete"),
]
