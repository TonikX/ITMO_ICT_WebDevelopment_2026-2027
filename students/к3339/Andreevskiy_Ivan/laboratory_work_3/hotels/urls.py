from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
for prefix, view in [
    ("floors", views.FloorViewSet),
    ("room-types", views.RoomTypeViewSet),
    ("rooms", views.RoomViewSet),
    ("guests", views.GuestViewSet),
    ("stays", views.StayViewSet),
    ("stay-guests", views.StayGuestViewSet),
    ("employees", views.EmployeeViewSet),
    ("cleaning-schedules", views.CleaningScheduleViewSet),
]:
    router.register(prefix, view)
urlpatterns = [
    path("analytics/room-history/", views.RoomHistoryView.as_view()),
    path("analytics/city-guests/", views.CityGuestsView.as_view()),
    path("analytics/cleaners/", views.CleanersView.as_view()),
    path("analytics/vacancies/", views.VacanciesView.as_view()),
    path("analytics/concurrent-guests/", views.ConcurrentGuestsView.as_view()),
    path("reports/quarterly/", views.QuarterlyReportView.as_view()),
    path("", include(router.urls)),
]
