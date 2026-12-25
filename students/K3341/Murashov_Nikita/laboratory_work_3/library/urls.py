"""Маршрутизация REST API приложения `library`: роутер ресурсов и отчётные эндпоинты."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

# Ресурсы CRUD и предметных @action-операций (подключаются под префиксом /api/).
router = DefaultRouter()
router.register("halls", views.ReadingHallViewSet, basename="hall")
router.register("books", views.BookViewSet, basename="book")
router.register("copies", views.BookCopyViewSet, basename="copy")
router.register("movements", views.StockMovementViewSet, basename="movement")
router.register("readers", views.ReaderCardViewSet, basename="reader")
router.register("loans", views.BookLoanViewSet, basename="loan")

urlpatterns = [
    path("", include(router.urls)),
    # Аналитические запросы (5 выборок по предметной области + месячный отчёт)
    path("reports/reader-books/", views.ReaderBooksReportView.as_view(), name="report-reader-books"),
    path("reports/overdue-readers/", views.OverdueReadersReportView.as_view(), name="report-overdue-readers"),
    path("reports/rare-book-holders/", views.RareBookHoldersReportView.as_view(), name="report-rare-book-holders"),
    path("reports/under-20/", views.ReadersUnder20ReportView.as_view(), name="report-under-20"),
    path("reports/education-stats/", views.EducationStatsReportView.as_view(), name="report-education-stats"),
    path("reports/monthly/", views.MonthlyReportView.as_view(), name="report-monthly"),
]
