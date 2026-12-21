from django.urls import path
from rest_framework import generics, serializers

from warriors.models import Profession, Warrior


class PracticeWarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ["id", "name", "race"]


class WarriorList(generics.ListAPIView):
    queryset = Warrior.objects.order_by("-id")
    serializer_class = PracticeWarriorSerializer


class WarriorCreate(generics.CreateAPIView):
    serializer_class = PracticeWarriorSerializer

    def perform_create(self, serializer):
        # В модели из практики 3.2 профессия обязательна.
        profession, _ = Profession.objects.get_or_create(title="Новичок")
        serializer.save(profession=profession)


urlpatterns = [
    path("warriors/list/", WarriorList.as_view()),
    path("warrior/create1", WarriorCreate.as_view()),
]
