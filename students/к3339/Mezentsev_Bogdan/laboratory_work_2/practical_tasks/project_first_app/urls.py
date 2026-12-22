from django.urls import path

from . import views


app_name = "project_first_app"

urlpatterns = [
    path(
        "owners/",
        views.get_owners_list,
        name="owners_list",
    ),
    path(
        "owner/<int:owner_id>/",
        views.get_owner_info_by_id,
        name="owner_detail",
    ),
    path(
        "cars/",
        views.CarListView.as_view(),
        name="cars_list",
    ),
    path(
        "car/<int:pk>/",
        views.CarDetailView.as_view(),
        name="car_detail",
    ),
    path(
        "car/<int:pk>/update/",
        views.CarUpdateView.as_view(),
        name="car_update",
    ),
    path(
        "owners/create/",
        views.create_owner,
        name="owner_create",
    ),
    path(
        "cars/create/",
        views.CarCreateView.as_view(),
        name="car_create",
    ),
    path(
        "car/<int:pk>/delete/",
        views.CarDeleteView.as_view(),
        name="car_delete",
    ),
]
