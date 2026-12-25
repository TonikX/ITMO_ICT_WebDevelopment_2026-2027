from django.urls import path, include
from djoser.views import UserViewSet, TokenCreateView, TokenDestroyView
from rest_framework.routers import SimpleRouter
from core import views, account

router = SimpleRouter()
for name, cls in [
    ("rooms", views.Rooms), ("subjects", views.Subjects),
    ("teachers", views.Teachers), ("assignments", views.Assignments),
    ("groups", views.Groups), ("students", views.Students),
    ("semesters", views.Semesters), ("lessons", views.Lessons),
    ("grades", views.Grades),
]:
    router.register(name, cls)

urlpatterns = [
    path("auth/users/", UserViewSet.as_view({"post": "create"})),
    path("auth/users/me/", account.Profile.as_view()),
    path("auth/users/set_password/", account.Password.as_view()),
    path("auth/token/login/", TokenCreateView.as_view()),
    path("auth/token/logout/", TokenDestroyView.as_view()),
    path("api/", include(router.urls)),
] + [path(f"api/queries/{key}/", views.Queries.as_view(kind=key))
     for key in views.Queries.schemas]

