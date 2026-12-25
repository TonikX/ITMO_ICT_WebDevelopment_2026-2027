from rest_framework import generics
from .models import Warrior
from .serializers import WarriorSerializer


class WarriorListAPIView(generics.ListAPIView):
    queryset = Warrior.objects.order_by('id')
    serializer_class = WarriorSerializer


class WarriorCreateAPIView(generics.ListCreateAPIView):
    queryset = Warrior.objects.order_by('id')
    serializer_class = WarriorSerializer
