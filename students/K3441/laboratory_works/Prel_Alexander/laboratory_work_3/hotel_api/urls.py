from rest_framework.routers import DefaultRouter
from . import views
from .analytics import AnalyticsViewSet

router = DefaultRouter()
for prefix, view, basename in [
    ("floors", views.FloorViewSet, "floor"),
    ("room-types", views.RoomTypeViewSet, "roomtype"),
    ("rooms", views.RoomViewSet, "room"),
    ("clients", views.ClientViewSet, "client"),
    ("stays", views.StayViewSet, "stay"),
    ("employees", views.EmployeeViewSet, "employee"),
    ("schedules", views.ScheduleViewSet, "schedule"),
    ("analytics", AnalyticsViewSet, "analytics"),
]:
    router.register(prefix, view, basename=basename)
urlpatterns = router.urls
