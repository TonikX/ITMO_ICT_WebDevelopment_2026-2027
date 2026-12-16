from django.urls import include, path
from rest_framework.generics import ListCreateAPIView
from rest_framework.permissions import AllowAny

from warriors_app.models import Warrior
from warriors_app.serializers import WarriorSerializer


class WarriorListCreateView(ListCreateAPIView):
    queryset = Warrior.objects.order_by("pk")
    serializer_class = WarriorSerializer
    permission_classes = [AllowAny]


urlpatterns = [
    path("war/warriors/", WarriorListCreateView.as_view(), name="warrior-list-create"),
    path("war/", include("warriors_app.urls")),
]
