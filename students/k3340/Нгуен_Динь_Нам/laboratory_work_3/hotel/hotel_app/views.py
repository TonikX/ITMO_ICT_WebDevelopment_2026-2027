from django.db.models.deletion import ProtectedError
from rest_framework import viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import (
    RoomType,
    Floor,
    Room,
    Client,
    Stay,
    Employee,
    CleaningSchedule
)
from .serializers import (
    RoomTypeSerializer,
    FloorSerializer,
    RoomSerializer,
    ClientSerializer,
    StaySerializer,
    EmployeeSerializer,
    CleaningScheduleSerializer,
    FloorDetailSerializer,
    ClientDetailSerializer
)

class BaseViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {
                    "detail":
                        "Удаление невозможно: объект связан с другими записями."
                },
                status=status.HTTP_409_CONFLICT
            )

class RoomTypeViewSet(BaseViewSet):
    queryset = RoomType.objects.order_by("id")
    serializer_class = RoomTypeSerializer

class FloorViewSet(BaseViewSet):
    queryset = Floor.objects.order_by("number")
    serializer_class = FloorSerializer

    def get_serializer_class(self):
        if self.action == "retrieve":
            return FloorDetailSerializer

        return FloorSerializer

    def get_queryset(self):
        queryset = super().get_queryset()

        if self.action == "retrieve":
            queryset = queryset.prefetch_related("rooms")

        return queryset

class RoomViewSet(BaseViewSet):
    queryset = Room.objects.order_by("number")
    serializer_class = RoomSerializer

class ClientViewSet(BaseViewSet):
    queryset = Client.objects.order_by("id")
    serializer_class = ClientSerializer

    def get_serializer_class(self):
        if self.action == "retrieve":
            return ClientDetailSerializer

        return ClientSerializer

class StayViewSet(BaseViewSet):
    queryset = Stay.objects.order_by("id")
    serializer_class = StaySerializer

class EmployeeViewSet(BaseViewSet):
    queryset = Employee.objects.order_by("id")
    serializer_class = EmployeeSerializer

class CleaningScheduleViewSet(BaseViewSet):
    queryset = CleaningSchedule.objects.order_by("id")
    serializer_class = CleaningScheduleSerializer
    
