from django.urls import path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("authors", views.AuthorViewSet)
router.register("books", views.BookViewSet)
router.register("halls", views.HallViewSet)
router.register("readers", views.ReaderViewSet)
router.register("copies", views.CopyViewSet)
router.register("loans", views.LoanViewSet)

urlpatterns = router.urls + [
    path("analytics/overdue/", views.overdue),
    path("analytics/rare-books/", views.rare_books),
    path("analytics/under-20/", views.under_twenty),
    path("analytics/education/", views.education),
    path("reports/monthly/", views.monthly),
]
