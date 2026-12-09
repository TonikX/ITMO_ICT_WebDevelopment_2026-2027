from rest_framework import generics

from .models import Warrior
from .serializers import WarriorSerializer


class WarriorListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.all()
    serializer_class = WarriorSerializer


class WarriorCreateAPIView(generics.CreateAPIView):
    serializer_class = WarriorSerializer
