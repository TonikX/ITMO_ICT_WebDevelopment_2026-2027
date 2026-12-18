from django.urls import path
from .views import *

app_name = 'bus'

urlpatterns = [
    path('buses/', BusAPIView.as_view(), name='bus-list'),
    path('buses/all/', AllBusAPIView.as_view(), name='bus-list-all'),
    path('buses/<int:id>/', BusByIdAPIView.as_view(), name='bus-detail'),
    path('buses/<int:id>/delete/', BusDeleteAPIView.as_view(), name='bus-delete'),
    path('bus-types/', BusTypeAPIView.as_view(), name='bus-type-list'),
    path('bus-types/<int:id>/', BusTypeByIdAPIView.as_view(), name='bus-type-detail'),

    path('routes/', RouteAPIView.as_view(), name='route-list'),
    path('routes/all/', AllRouteAPIView.as_view(), name='route-list-all'),
    path('routes/<int:id>/', RouteByIdAPIView.as_view(), name='route-detail'),
    path('routes/delete/<int:id>/', RouteDeleteAPIView.as_view(), name='route-delete'),

    path('drivers/', DriverAPIView.as_view(), name='driver-list'),
    path('drivers/all/', AllDriverAPIView.as_view(), name='driver-list-all'),
    path('drivers/<int:id>/', DriverByIdAPIView.as_view(), name='driver-detail'),
    path('drivers/<int:id>/delete/', DriverDeleteAPIView.as_view(), name='driver-delete'),

    path('driver-classes/', DriverClassAPIView.as_view(), name='driver-class-list'),
    path('salary-rates/', SalaryRateAPIView.as_view(), name='salary-rate-list'),
    path('salary-rates/<int:id>/', SalaryRateByIdAPIView.as_view(), name='salary-rate-detail'),

    path('schedules/', WorkScheduleAPIView.as_view(), name='schedule-list'),
    path('schedules/<int:id>/', WorkScheduleByIdAPIView.as_view(), name='schedule-detail'),

    path('line-statuses/', BusLineStatusAPIView.as_view(), name='line-status-list'),
    path('line-statuses/<int:id>/', BusLineStatusByIdAPIView.as_view(), name='line-status-detail'),

    path('reports/routes/<int:id>/', RouteDriversReportAPIView.as_view(), name='route-drivers-report'),
    path('reports/routes/', RouteMovementReportAPIView.as_view(), name='route-movement-report'),
    path('reports/drivers/by-class/', DriversByClassReportAPIView.as_view(), name='drivers-by-class-report'),
    path('reports/buses/by-type/', FleetByBusTypeReportAPIView.as_view(), name='buses-by-type-report'),
    path('reports/bus-types/', FleetByBusTypeReportAPIView.as_view(), name='bus-types-report'),
]