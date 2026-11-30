from rest_framework import viewsets

from .models import (
    AnimalSpecies,
    HabitatZone,
    Animal,
    DietType,
    Diet,
    AnimalDiet,
    Department,
    Building,
    Enclosure,
    Feature,
    EnclosureFeature,
    AnimalPlacement,
    Employee,
    Keeper,
    Veterinarian,
    AnimalKeeper,
    AnimalVeterinarian,
    BirdWintering,
    AnimalHibernation,
    Organization,
    AnimalPurchase,
    AnimalRental,
)

from .serializers import (
    AnimalSpeciesSerializer,
    AnimalSpeciesDetailSerializer,
    HabitatZoneSerializer,
    AnimalSerializer,
    DietTypeSerializer,
    DietSerializer,
    AnimalDietSerializer,
    DietDetailSerializer,
    DepartmentSerializer,
    BuildingSerializer,
    EnclosureSerializer,
    FeatureSerializer,
    EnclosureFeatureSerializer,
    AnimalPlacementSerializer,
    EmployeeSerializer,
    KeeperSerializer,
    VeterinarianSerializer,
    AnimalKeeperSerializer,
    AnimalVeterinarianSerializer,
    BirdWinteringSerializer,
    AnimalHibernationSerializer,
    OrganizationSerializer,
    AnimalPurchaseSerializer,
    AnimalRentalSerializer,
)


class AnimalSpeciesViewSet(viewsets.ModelViewSet):
    queryset = AnimalSpecies.objects.all()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return AnimalSpeciesDetailSerializer

        return AnimalSpeciesSerializer


class HabitatZoneViewSet(viewsets.ModelViewSet):
    queryset = HabitatZone.objects.all()
    serializer_class = HabitatZoneSerializer


class AnimalViewSet(viewsets.ModelViewSet):
    queryset = Animal.objects.all()
    serializer_class = AnimalSerializer


class DietTypeViewSet(viewsets.ModelViewSet):
    queryset = DietType.objects.all()
    serializer_class = DietTypeSerializer


class DietViewSet(viewsets.ModelViewSet):
    queryset = Diet.objects.all()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return DietDetailSerializer

        return DietSerializer


class AnimalDietViewSet(viewsets.ModelViewSet):
    queryset = AnimalDiet.objects.all()
    serializer_class = AnimalDietSerializer


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer


class BuildingViewSet(viewsets.ModelViewSet):
    queryset = Building.objects.all()
    serializer_class = BuildingSerializer


class EnclosureViewSet(viewsets.ModelViewSet):
    queryset = Enclosure.objects.all()
    serializer_class = EnclosureSerializer


class FeatureViewSet(viewsets.ModelViewSet):
    queryset = Feature.objects.all()
    serializer_class = FeatureSerializer


class EnclosureFeatureViewSet(viewsets.ModelViewSet):
    queryset = EnclosureFeature.objects.all()
    serializer_class = EnclosureFeatureSerializer


class AnimalPlacementViewSet(viewsets.ModelViewSet):
    queryset = AnimalPlacement.objects.all()
    serializer_class = AnimalPlacementSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer


class KeeperViewSet(viewsets.ModelViewSet):
    queryset = Keeper.objects.all()
    serializer_class = KeeperSerializer


class VeterinarianViewSet(viewsets.ModelViewSet):
    queryset = Veterinarian.objects.all()
    serializer_class = VeterinarianSerializer


class AnimalKeeperViewSet(viewsets.ModelViewSet):
    queryset = AnimalKeeper.objects.all()
    serializer_class = AnimalKeeperSerializer


class AnimalVeterinarianViewSet(viewsets.ModelViewSet):
    queryset = AnimalVeterinarian.objects.all()
    serializer_class = AnimalVeterinarianSerializer


class BirdWinteringViewSet(viewsets.ModelViewSet):
    queryset = BirdWintering.objects.all()
    serializer_class = BirdWinteringSerializer


class AnimalHibernationViewSet(viewsets.ModelViewSet):
    queryset = AnimalHibernation.objects.all()
    serializer_class = AnimalHibernationSerializer


class OrganizationViewSet(viewsets.ModelViewSet):
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer


class AnimalPurchaseViewSet(viewsets.ModelViewSet):
    queryset = AnimalPurchase.objects.all()
    serializer_class = AnimalPurchaseSerializer


class AnimalRentalViewSet(viewsets.ModelViewSet):
    queryset = AnimalRental.objects.all()
    serializer_class = AnimalRentalSerializer