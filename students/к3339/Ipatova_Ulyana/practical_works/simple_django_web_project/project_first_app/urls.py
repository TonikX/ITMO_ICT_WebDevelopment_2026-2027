from django.urls import path

from .views import (
    CarCreateView,
    CarDeleteView,
    CarDetailView,
    CarListView,
    CarUpdateView,
    owner_create,
    owner_detail,
    owner_list,
)


urlpatterns = [
    path('owner/<int:owner_id>', owner_detail, name='owner_detail'),
    path('owners/', owner_list, name='owner_list'),
    path('owners/create/', owner_create, name='owner_create'),
    path('cars/', CarListView.as_view(), name='car_list'),
    path('cars/create/', CarCreateView.as_view(), name='car_create'),
    path('car/<int:pk>', CarDetailView.as_view(), name='car_detail'),
    path('car/<int:pk>/edit/', CarUpdateView.as_view(), name='car_update'),
    path('car/<int:pk>/delete/', CarDeleteView.as_view(), name='car_delete'),
]
