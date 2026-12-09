from rest_framework.routers import DefaultRouter

from .views import (
    ReadingHallViewSet,
    ReaderViewSet,
    BookViewSet,
    BookCopyViewSet,
    BookLoanViewSet,
    AnalyticsViewSet,
)


router = DefaultRouter()

router.register(
    r'halls',
    ReadingHallViewSet
)

router.register(
    r'readers',
    ReaderViewSet
)

router.register(
    r'books',
    BookViewSet
)

router.register(
    r'copies',
    BookCopyViewSet
)

router.register(
    r'loans',
    BookLoanViewSet
)

router.register(
    r'analytics',
    AnalyticsViewSet,
    basename='analytics'
)

urlpatterns = router.urls
