from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import analytics, views

# Router сам создаёт адреса: список, создание, просмотр, изменение, удаление
router = DefaultRouter()
router.register('room-types', views.RoomTypeViewSet)
router.register('floors', views.FloorViewSet)
router.register('rooms', views.RoomViewSet)
router.register('clients', views.ClientViewSet)
router.register('stays', views.StayViewSet)
router.register('employees', views.EmployeeViewSet)
router.register('schedule', views.CleaningScheduleViewSet)

urlpatterns = [
    # аналитические запросы
    path('analytics/room-clients/', analytics.RoomClientsView.as_view()),
    path('analytics/city-clients/', analytics.CityClientsView.as_view()),
    path('analytics/cleaner/', analytics.CleanerView.as_view()),
    path('analytics/free-rooms/', analytics.FreeRoomsView.as_view()),
    path('analytics/cohabitants/', analytics.CohabitantsView.as_view()),
    # квартальный отчёт
    path('reports/quarterly/', analytics.QuarterlyReportView.as_view()),
    # CRUD
    path('', include(router.urls)),
]