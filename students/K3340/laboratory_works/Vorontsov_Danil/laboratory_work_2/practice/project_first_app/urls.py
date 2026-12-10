from django.urls import path

from . import views

urlpatterns = [
    path("", views.owners, name="owners"),
    path("owner/add/", views.add_owner, name="owner_add"),
    path("owner/<int:pk>/", views.owner, name="owner"),
    path("cars/", views.CarList.as_view(), name="car_list"),
    path("cars/add/", views.CarCreate.as_view(), name="car_add"),
    path("cars/<int:pk>/", views.CarDetail.as_view(), name="car_detail"),
    path("cars/<int:pk>/edit/", views.CarUpdate.as_view(), name="car_edit"),
    path("cars/<int:pk>/delete/", views.CarDelete.as_view(), name="car_delete"),
]
