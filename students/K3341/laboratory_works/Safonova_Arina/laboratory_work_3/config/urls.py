from django.urls import include, path
from djoser.views import UserViewSet
from rest_framework.routers import DefaultRouter

from distribution import analytics, views

router = DefaultRouter()
router.register('newspapers', views.NewspaperViewSet)
router.register('issues', views.NewspaperIssueViewSet)
router.register('printing-houses', views.PrintingHouseViewSet)
router.register('post-offices', views.PostOfficeViewSet)
router.register('print-runs', views.PrintRunViewSet)
router.register('deliveries', views.DeliveryViewSet)

urlpatterns = [
    path('auth/users/', UserViewSet.as_view({'post': 'create'})),
    path('auth/users/me/', UserViewSet.as_view({'get': 'me'})),
    path('auth/', include('djoser.urls.authtoken')),
    path('api/', include(router.urls)),
    path('api/analytics/printing-addresses/', analytics.printing_addresses),
    path('api/analytics/largest-editor/', analytics.largest_editor),
    path('api/analytics/expensive-destinations/', analytics.expensive_destinations),
    path('api/analytics/small-deliveries/', analytics.small_deliveries),
    path('api/analytics/newspaper-destinations/', analytics.newspaper_destinations),
    path('api/report/', analytics.report),
]
