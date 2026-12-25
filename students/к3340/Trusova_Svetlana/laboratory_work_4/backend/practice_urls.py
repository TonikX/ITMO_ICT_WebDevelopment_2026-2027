from django.urls import path
from rest_framework import generics, serializers
from warriors.models import Warrior


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ("id", "name", "race")


class WarriorList(generics.ListAPIView):
    queryset = Warrior.objects.order_by("-pk")
    serializer_class = WarriorSerializer


class WarriorCreate(generics.CreateAPIView):
    serializer_class = WarriorSerializer


urlpatterns = [
    path("warriors/list/", WarriorList.as_view()),
    path("warrior/create1", WarriorCreate.as_view()),
]
