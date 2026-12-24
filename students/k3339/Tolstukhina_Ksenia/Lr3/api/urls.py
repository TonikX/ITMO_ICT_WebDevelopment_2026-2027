from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'api'

router = DefaultRouter()
router.register(r'clubs', views.ClubViewSet)
router.register(r'mountains', views.MountainViewSet)
router.register(r'statuses', views.AscentStatusViewSet)
router.register(r'incidents', views.IncidentViewSet)
router.register(r'participants', views.AscentParticipantViewSet)
router.register(r'ascents', views.AscentViewSet)

urlpatterns = [
    path('', include(router.urls)),

    # пути для вложенных объектов (1:N)
    path('mountains/<int:pk>/ascents/', views.MountainAscentsAPIView.as_view(), name='mountain-ascents'),

    # аналитические эндпоинты
    path('analytics/alpinists-by-period/', views.AlpinistsByPeriodAPIView.as_view(), name='alpinists-period'),
    path('analytics/ascents-by-period/', views.AscentsByPeriodAPIView.as_view(), name='ascents-period'),
    path('analytics/mountains-alpinists-count/', views.AlpinistsCountByMountainAPIView.as_view(), name='mountains-count'),
    path('analytics/mountains-without-ascents/', views.MountainsWithoutAscentsAPIView.as_view(), name='mountains-empty'),
    path('analytics/alpinist-ascents/', views.AlpinistAscentsCountAPIView.as_view(), name='alpinist-ascents'),

    # отчет
    path('reports/mountain/<int:mountain_id>/', views.MountainReportAPIView.as_view(), name='mountain-report'),
]
