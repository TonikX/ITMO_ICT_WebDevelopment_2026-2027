"""Маршруты проекта практических работ 2.1–2.3."""

from django.contrib import admin
from django.urls import path

from project_first_app import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # FBV: владельцы
    path('', views.owner_list, name='owner_list'),
    path('owner/create/', views.owner_create, name='owner_create'),

    # CBV: автомобили
    path('cars/', views.CarList.as_view(), name='car_list'),
    path('cars/<int:pk>/', views.CarDetail.as_view(), name='car_detail'),
    path('cars/create/', views.CarCreate.as_view(), name='car_create'),
    path('cars/<int:pk>/update/', views.CarUpdate.as_view(), name='car_update'),
    path('cars/<int:pk>/delete/', views.CarDelete.as_view(), name='car_delete'),
]
