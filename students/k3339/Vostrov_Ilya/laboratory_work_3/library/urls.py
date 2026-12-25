from django.urls import path, include
from rest_framework.routers import APIRootView, DefaultRouter
from rest_framework.permissions import AllowAny
from . import views


class LibraryRoot(APIRootView):
    permission_classes = [AllowAny]


router = DefaultRouter()
router.APIRootView = LibraryRoot
router.register('halls', views.HallViewSet)
router.register('authors', views.AuthorViewSet)
router.register('books', views.BookViewSet)
router.register('book-authors', views.BookAuthorViewSet)
router.register('readers', views.ReaderViewSet)
router.register('periods', views.PeriodViewSet)
router.register('movements', views.MovementViewSet)
router.register('loans', views.LoanViewSet)
urlpatterns = [path('', include(router.urls)),
    path('analytics/overdue/', views.overdue),
    path('analytics/rare-books/', views.rare_books),
    path('analytics/under-20/', views.under_20),
    path('analytics/education/', views.education),
    path('reports/monthly/', views.report)]
