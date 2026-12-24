from rest_framework import generics, serializers

from .models import Warrior


class WarriorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warrior
        fields = ("id", "name", "race")


class WarriorListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.all().order_by("id")
    serializer_class = WarriorSerializer


class WarriorCreateAPIView(generics.CreateAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer
