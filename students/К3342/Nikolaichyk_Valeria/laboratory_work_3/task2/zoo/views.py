from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import (
    Animal,
    AnimalDiet,
    AnimalEnclosure,
    AnimalKeeper,
    AnimalLease,
    AnimalPurchase,
    Bird,
    Building,
    Department,
    Diet,
    DietType,
    Employee,
    Enclosure,
    HabitatZone,
    Organization,
    Reptile,
    Species,
    VeterinarianAssignment,
    Zoo,
)
from .serializers import (
    AnimalDietSerializer,
    AnimalEnclosureSerializer,
    AnimalKeeperSerializer,
    AnimalKeepersSerializer,
    AnimalLeaseSerializer,
    AnimalPurchaseSerializer,
    AnimalSerializer,
    BirdSerializer,
    BuildingSerializer,
    DepartmentAnimalsSerializer,
    DepartmentSerializer,
    DietSerializer,
    DietTypeSerializer,
    EmployeeSerializer,
    EnclosureSerializer,
    HabitatZoneSerializer,
    OrganizationSerializer,
    ReptileSerializer,
    SpeciesSerializer,
    VeterinarianAssignmentSerializer,
    ZooSerializer,
)


class SpeciesViewSet(viewsets.ModelViewSet):
    queryset = Species.objects.order_by("id")
    serializer_class = SpeciesSerializer

class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.order_by("id")
    serializer_class = DepartmentSerializer

    @action(detail=True, methods=["get"], url_path="animals")
    def animals(self, request, pk=None):
        department = self.get_object()
        serializer = DepartmentAnimalsSerializer(department)
        return Response(serializer.data)


class HabitatZoneViewSet(viewsets.ModelViewSet):
    queryset = HabitatZone.objects.order_by("id")
    serializer_class = HabitatZoneSerializer


class AnimalViewSet(viewsets.ModelViewSet):
    queryset = Animal.objects.order_by("id")
    serializer_class = AnimalSerializer
    @action(detail=True, methods=["get"], url_path="keepers")
    def keepers(self, request, pk=None):
        animal = self.get_object()
        serializer = AnimalKeepersSerializer(animal)
        return Response(serializer.data)

class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.order_by("id")
    serializer_class = EmployeeSerializer


class AnimalKeeperViewSet(viewsets.ModelViewSet):
    queryset = AnimalKeeper.objects.order_by("id")
    serializer_class = AnimalKeeperSerializer

class BuildingViewSet(viewsets.ModelViewSet):
    queryset = Building.objects.order_by("id")
    serializer_class = BuildingSerializer


class EnclosureViewSet(viewsets.ModelViewSet):
    queryset = Enclosure.objects.order_by("id")
    serializer_class = EnclosureSerializer


class AnimalEnclosureViewSet(viewsets.ModelViewSet):
    queryset = AnimalEnclosure.objects.order_by("id")
    serializer_class = AnimalEnclosureSerializer

class ZooViewSet(viewsets.ModelViewSet):
    queryset = Zoo.objects.order_by("id")
    serializer_class = ZooSerializer


class AnimalLeaseViewSet(viewsets.ModelViewSet):
    queryset = AnimalLease.objects.order_by("id")
    serializer_class = AnimalLeaseSerializer

class BirdViewSet(viewsets.ModelViewSet):
    queryset = Bird.objects.order_by("pk")
    serializer_class = BirdSerializer


class ReptileViewSet(viewsets.ModelViewSet):
    queryset = Reptile.objects.order_by("pk")
    serializer_class = ReptileSerializer


class DietTypeViewSet(viewsets.ModelViewSet):
    queryset = DietType.objects.order_by("pk")
    serializer_class = DietTypeSerializer


class DietViewSet(viewsets.ModelViewSet):
    queryset = Diet.objects.order_by("pk")
    serializer_class = DietSerializer


class AnimalDietViewSet(viewsets.ModelViewSet):
    queryset = AnimalDiet.objects.order_by("pk")
    serializer_class = AnimalDietSerializer


class VeterinarianAssignmentViewSet(viewsets.ModelViewSet):
    queryset = VeterinarianAssignment.objects.order_by("pk")
    serializer_class = VeterinarianAssignmentSerializer


class OrganizationViewSet(viewsets.ModelViewSet):
    queryset = Organization.objects.order_by("pk")
    serializer_class = OrganizationSerializer


class AnimalPurchaseViewSet(viewsets.ModelViewSet):
    queryset = AnimalPurchase.objects.order_by("pk")
    serializer_class = AnimalPurchaseSerializer