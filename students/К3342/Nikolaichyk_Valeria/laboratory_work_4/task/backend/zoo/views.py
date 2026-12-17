from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction
from django.db.models import Q
from rest_framework import serializers, status
from django.shortcuts import get_object_or_404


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

    @action(detail=False, methods=["post"], url_path="transfer")
    @transaction.atomic
    def transfer(self, request):

        class TransferSerializer(serializers.Serializer):
            animal = serializers.IntegerField(min_value=1)
            enclosure = serializers.IntegerField(min_value=1)
            transfer_date = serializers.DateField()

        input_serializer = TransferSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        data = input_serializer.validated_data

        animal = get_object_or_404(
            Animal.objects.select_for_update(),
            pk=data["animal"]
        )

        new_enclosure = get_object_or_404(
            Enclosure.objects.select_for_update(),
            pk=data["enclosure"]
        )

        transfer_date = data["transfer_date"]

        current_placement = (
            AnimalEnclosure.objects.select_for_update()
            .filter(
                animal=animal,
                start_date__lte=transfer_date
            )
            .filter(
                Q(end_date__isnull=True)
                | Q(end_date__gt=transfer_date)
            )
            .first()
        )

        if current_placement is None:
            raise serializers.ValidationError({
                "detail": "На выбранную дату нет действующего размещения."
            })

        if current_placement.enclosure_id == new_enclosure.id:
            raise serializers.ValidationError({
                "detail": "Животное уже находится в этом вольере."
            })

        if new_enclosure.building.department_id != animal.department_id:
            raise serializers.ValidationError({
                "detail": "Переселение возможно только в пределах одного отдела."
            })

        if transfer_date <= current_placement.start_date:
            raise serializers.ValidationError({
                "detail": "Дата переселения должна быть позже даты заселения."
            })

        previous_end_date = current_placement.end_date

        current_placement.end_date = transfer_date
        current_placement.save(update_fields=["end_date"])

        serializer = AnimalEnclosureSerializer(
            data={
                "animal": animal.id,
                "enclosure": new_enclosure.id,
                "start_date": transfer_date,
                "end_date": previous_end_date
            }
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {
                "message": "Животное успешно переселено",
                "previous_placement": AnimalEnclosureSerializer(
                    current_placement
                ).data,
                "new_placement": serializer.data
            },
            status=status.HTTP_201_CREATED
        )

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