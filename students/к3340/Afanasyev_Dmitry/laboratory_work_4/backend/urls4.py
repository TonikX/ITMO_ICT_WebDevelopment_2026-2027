from django.urls import include, path
from djoser.views import UserViewSet
from rest_framework.generics import ListCreateAPIView
from rest_framework.pagination import PageNumberPagination
from warriors.models import Warrior
from warriors.views import WarriorSerializer


class PracticePage(PageNumberPagination):
    page_size = 20


class PracticeWarriors(ListCreateAPIView):
    queryset = Warrior.objects.order_by("id")
    serializer_class = WarriorSerializer
    pagination_class = PracticePage


urlpatterns = [
    path("auth/users/me/", UserViewSet.as_view({"get": "me", "patch": "me"})),
    path("auth/users/set_password/", UserViewSet.as_view({"post": "set_password"})),
    path("warriors/list/", PracticeWarriors.as_view(http_method_names=["get"])),
    path("warrior/create1", PracticeWarriors.as_view(http_method_names=["post"])),
    path("", include("config.urls")),
]
