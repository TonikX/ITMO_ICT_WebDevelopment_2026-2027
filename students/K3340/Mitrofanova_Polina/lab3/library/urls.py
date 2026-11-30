from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ReadingRoomViewSet, BookViewSet, ReaderViewSet,
    BookLoanViewSet, LibraryAnalyticsView, MonthlyReportView
)

router = DefaultRouter()
router.register(r'rooms', ReadingRoomViewSet)
router.register(r'books', BookViewSet)
router.register(r'readers', ReaderViewSet)
router.register(r'loans', BookLoanViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('analytics/', LibraryAnalyticsView.as_view(), name='library-analytics'),
    path('reports/monthly/', MonthlyReportView.as_view(), name='monthly-report'),
]