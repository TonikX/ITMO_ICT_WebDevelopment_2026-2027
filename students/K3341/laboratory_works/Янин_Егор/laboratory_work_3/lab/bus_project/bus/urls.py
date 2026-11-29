from django.urls import path
from .views import *

app_name = 'bus'

urlpatterns = [
    path('buses/', BusAPIView.as_view(), name='bus-list'),
    path('buses/<int:id>/', BusByIdAPIView.as_view(), name='bus-detail'),
    path('buses/<int:id>/delete/', BusDeleteAPIView.as_view(), name='bus-delete'),
    path('bus-types/', BusTypeAPIView.as_view(), name='bus-type-list'),
    path('bus-types/<int:id>/', BusTypeByIdAPIView.as_view(), name='bus-type-detail'),

    path('drivers/', DriverAPIView.as_view(), name='driver-list'),
    path('drivers/<int:id>/', DriverByIdAPIView.as_view(), name='driver-detail'),
    path('drivers/<int:id>/delete/', DriverDeleteAPIView.as_view(), name='driver-delete'),

    path('driver-classes/', DriverClassAPIView.as_view(), name='driver-class-list'),
    path('salary-rates/', SalaryRateAPIView.as_view(), name='salary-rate-list'),
    path('salary-rates/<int:id>/', SalaryRateByIdAPIView.as_view(), name='salary-rate-detail'),
]