from django.urls import path
from .views import *

app_name = 'bus'

urlpatterns = [
    path('buses/', BusAPIView.as_view(), name='bus-list'),
    path('buses/<int:id>/', BusByIdAPIView.as_view(), name='bus-detail'),
    path('buses/<int:id>/delete/', BusDeleteAPIView.as_view(), name='bus-delete'),
    path('drivers/', DriverAPIView.as_view(), name='driver-list'),
    path('drivers/<int:id>/', DriverByIdAPIView.as_view(), name='driver-detail'),
    path('drivers/<int:id>/delete/', DriverDeleteAPIView.as_view(), name='driver-delete'),
]