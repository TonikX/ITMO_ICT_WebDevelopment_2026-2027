from django.urls import path
from .views import *

app_name = 'bus'

urlpatterns = [
    path('buses/', BusAPIView.as_view(), name='bus-list'),
    path('buses/<int:id>/', BusByIdAPIView.as_view(), name='bus-detail'),
]