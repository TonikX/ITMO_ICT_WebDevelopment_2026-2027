from django.contrib import admin
from django.urls import include, path
from djoser.views import UserViewSet
from rest_framework.routers import DefaultRouter

from shop.views import (
    AuthorViewSet,
    BookViewSet,
    ContractViewSet,
    CustomerViewSet,
    EmployeeViewSet,
    FinancialTransactionViewSet,
    OrderViewSet,
    ReportViewSet,
)

router = DefaultRouter()
router.register("authors", AuthorViewSet)
router.register("employees", EmployeeViewSet)
router.register("contracts", ContractViewSet)
router.register("books", BookViewSet)
router.register("customers", CustomerViewSet)
router.register("orders", OrderViewSet)
router.register("financial-transactions", FinancialTransactionViewSet)
router.register("reports", ReportViewSet, basename="reports")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api-auth/", include("rest_framework.urls", namespace="rest_framework")),
    path("api/auth/users/", UserViewSet.as_view({"post": "create"}), name="user-list"),
    path(
        "api/auth/users/me/",
        UserViewSet.as_view({"get": "me", "put": "me", "patch": "me", "delete": "me"}),
        name="user-me",
    ),
    path("api/auth/", include("djoser.urls.authtoken")),
    path("api/", include(router.urls)),
]
