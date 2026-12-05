from django.urls import path
from . import views as v

urlpatterns = [
    path("owners/", v.owners),
    path("owner/<int:pk>", v.owner),
    path("owners/new/", v.owner_create),
    path("cars/", v.CarList.as_view(), name="cars"),
    path("cars/new/", v.CarCreate.as_view()),
    path("cars/<int:pk>/", v.CarDetail.as_view()),
    path("cars/<int:pk>/edit/", v.CarUpdate.as_view()),
    path("cars/<int:pk>/delete/", v.CarDelete.as_view()),
]
