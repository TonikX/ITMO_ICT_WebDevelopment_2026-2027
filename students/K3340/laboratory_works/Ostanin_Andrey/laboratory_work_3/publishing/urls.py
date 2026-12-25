from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()

# Базовые CRUD
router.register(r'authors', views.AuthorViewSet)
router.register(r'genres', views.GenreViewSet)
router.register(r'customers', views.CustomerViewSet)
router.register(r'employees', views.EmployeeViewSet)

# Промежуточные M2M
router.register(r'contract-authors', views.ContractAuthorViewSet)
router.register(r'book-editors', views.BookEditorViewSet)

# Сложные CRUD с вложенностью
router.register(r'contracts', views.ContractViewSet)
router.register(r'books', views.BookViewSet)
router.register(r'order-items', views.OrderItemViewSet)
router.register(r'orders', views.OrderViewSet)
router.register(r'transactions', views.TransactionViewSet)

# Аналитика
router.register(r'analytics', views.AnalyticsViewSet, basename='analytics')

urlpatterns = [
    path('', include(router.urls)),
]