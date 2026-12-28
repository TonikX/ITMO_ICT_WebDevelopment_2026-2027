from django.urls import path
from . import views

urlpatterns = [path("owner/<int:pk>", views.owner, name="owner")]
urlpatterns += [
    path("", views.owners, name="owners"),
    path("owner/new/", views.create_owner, name="create_owner"),
    path("cars/", views.CarList.as_view(), name="cars"),
    path("cars/new/", views.CarCreate.as_view(), name="create_car"),
    path("cars/<int:pk>/", views.CarDetail.as_view(), name="car"),
    path("cars/<int:pk>/edit/", views.CarUpdate.as_view(), name="edit_car"),
    path("cars/<int:pk>/delete/", views.CarDelete.as_view(), name="delete_car"),
]
