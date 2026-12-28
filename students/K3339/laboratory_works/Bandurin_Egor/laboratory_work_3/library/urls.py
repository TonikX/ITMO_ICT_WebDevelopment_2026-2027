from rest_framework.routers import SimpleRouter

from . import views

router = SimpleRouter()
router.register("authors", views.AuthorViewSet)
router.register("books", views.BookViewSet)
router.register("halls", views.HallViewSet)
router.register("copies", views.CopyViewSet)
router.register("readers", views.ReaderViewSet)
router.register("loans", views.LoanViewSet)
router.register("reports", views.ReportViewSet, basename="report")
urlpatterns = router.urls
