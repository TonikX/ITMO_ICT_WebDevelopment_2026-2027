from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("authors", views.AuthorViewSet)
router.register("books", views.BookViewSet)
router.register("rooms", views.ReadingRoomViewSet)
router.register("readers", views.ReaderViewSet)
router.register("copies", views.CopyViewSet)
router.register("loans", views.LoanViewSet)

urlpatterns = [
    path("analytics/readers/<int:reader_id>/books/", views.reader_books, name="reader-books"),
    path("analytics/overdue-loans/", views.overdue, name="overdue-loans"),
    path("analytics/rare-books/", views.rare_books, name="rare-books"),
    path("analytics/readers-under-20/", views.young_readers, name="readers-under-20"),
    path("analytics/education/", views.education, name="education"),
    path("reports/monthly/", views.monthly, name="monthly-report"),
    path("", include(router.urls)),
]
