from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import reports, views

router = DefaultRouter()
router.register("authors", views.AuthorViewSet)
router.register("halls", views.HallViewSet)
router.register("books", views.BookViewSet)
router.register("copies", views.CopyViewSet)
router.register("readers", views.ReaderViewSet)
router.register("registrations", views.RegistrationViewSet)
router.register("issues", views.IssueViewSet)

urlpatterns = [
    path("", include(router.urls)),
    path("reports/reader-books/<int:reader_id>/", reports.ReaderBooksView.as_view()),
    path("reports/long-issues/", reports.LongIssuesView.as_view()),
    path("reports/rare-books/", reports.RareBooksView.as_view()),
    path("reports/young-readers/", reports.YoungReadersView.as_view()),
    path("reports/education/", reports.EducationView.as_view()),
    path("reports/month/", reports.MonthReportView.as_view()),
]
