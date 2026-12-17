from django.db.models import Count, Sum, Q, Prefetch

from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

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
    ZooSystemSettings
)

from .permissions import IsZooStaffOrAdmin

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
    ZooSystemSettingsSerializer
)


# CRUD API
class AnimalSpeciesViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = AnimalSpecies.objects.all()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return AnimalSpeciesDetailSerializer

        return AnimalSpeciesSerializer


class HabitatZoneViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = HabitatZone.objects.all()
    serializer_class = HabitatZoneSerializer


class AnimalViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = Animal.objects.all()
    serializer_class = AnimalSerializer


class DietTypeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = DietType.objects.all()
    serializer_class = DietTypeSerializer


class DietViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = Diet.objects.all()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return DietDetailSerializer

        return DietSerializer


class AnimalDietViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = AnimalDiet.objects.all()
    serializer_class = AnimalDietSerializer


class DepartmentViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer


class BuildingViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = Building.objects.all()
    serializer_class = BuildingSerializer


class EnclosureViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = Enclosure.objects.all()
    serializer_class = EnclosureSerializer


class FeatureViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = Feature.objects.all()
    serializer_class = FeatureSerializer


class EnclosureFeatureViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = EnclosureFeature.objects.all()
    serializer_class = EnclosureFeatureSerializer


class AnimalPlacementViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = AnimalPlacement.objects.all()
    serializer_class = AnimalPlacementSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer


class KeeperViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = Keeper.objects.all()
    serializer_class = KeeperSerializer


class VeterinarianViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = Veterinarian.objects.all()
    serializer_class = VeterinarianSerializer


class AnimalKeeperViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = AnimalKeeper.objects.all()
    serializer_class = AnimalKeeperSerializer


class AnimalVeterinarianViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = AnimalVeterinarian.objects.all()
    serializer_class = AnimalVeterinarianSerializer


class BirdWinteringViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = BirdWintering.objects.all()
    serializer_class = BirdWinteringSerializer


class AnimalHibernationViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = AnimalHibernation.objects.all()
    serializer_class = AnimalHibernationSerializer


class OrganizationViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer


class AnimalPurchaseViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = AnimalPurchase.objects.all()
    serializer_class = AnimalPurchaseSerializer


class AnimalRentalViewSet(viewsets.ModelViewSet):
    permission_classes = [IsZooStaffOrAdmin]
    queryset = AnimalRental.objects.all()
    serializer_class = AnimalRentalSerializer


# ANALYTICAL API
# 1. Количество животных по отделам
# GET /api/analytics/animals-by-department/

class AnimalsByDepartmentView(APIView):
    permission_classes = [IsZooStaffOrAdmin]

    def get(self, request):
        departments = Department.objects.annotate(
            animal_count=Count(
                'buildings__enclosures__animal_placements__animal',
                filter=Q(
                    buildings__enclosures__animal_placements__end_placement__isnull=True
                ),
                distinct=True
            )
        ).order_by('name_dept')

        result = [
            {
                'id_dept': department.id_dept,
                'name_dept': department.name_dept,
                'animal_count': department.animal_count
            }
            for department in departments
        ]

        return Response(result)


# 2. Животные в коммунальных вольерах
# GET /api/analytics/communal-animals/

class CommunalAnimalsView(APIView):
    permission_classes = [IsZooStaffOrAdmin]

    def get(self, request):
        animals = (
            Animal.objects
            .filter(
                placements__enclosure__type_enclosure='COMMUNAL',
                placements__end_placement__isnull=True
            )
            .distinct()
            .prefetch_related(
                Prefetch(
                    'placements',
                    queryset=AnimalPlacement.objects.filter(
                        enclosure__type_enclosure='COMMUNAL',
                        end_placement__isnull=True
                    ).select_related('enclosure'),
                    to_attr='active_communal_placements'
                )
            )
        )

        result = []

        for animal in animals:
            placement = animal.active_communal_placements[0]

            result.append({
                'id_animal': animal.id_animal,
                'name': animal.name,
                'enclosure': {
                    'id_enclosure': placement.enclosure.id_enclosure,
                    'num_enclosure': placement.enclosure.num_enclosure,
                    'type_enclosure': placement.enclosure.type_enclosure
                }
            })

        return Response(result)


# 3. Животные в том же здании
# GET /api/analytics/animals-in-same-building/<animal_id>/

class AnimalsInSameBuildingView(APIView):
    permission_classes = [IsZooStaffOrAdmin]

    def get(self, request, animal_id):
        try:
            target = Animal.objects.get(id_animal=animal_id)
        except Animal.DoesNotExist:
            return Response(
                {'detail': 'Animal not found.'},
                status=status.HTTP_404_NOT_FOUND
            )

        target_placement = (
            target.placements
            .filter(end_placement__isnull=True)
            .select_related('enclosure__building')
            .first()
        )

        if target_placement is None:
            return Response(
                {'detail': 'The animal has no active placement.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        building = target_placement.enclosure.building

        animals = (
            Animal.objects
            .filter(
                placements__enclosure__building=building,
                placements__end_placement__isnull=True
            )
            .exclude(id_animal=target.id_animal)
            .distinct()
            .order_by('id_animal')
        )

        result = {
            'target_animal': {
                'id_animal': target.id_animal,
                'name': target.name
            },
            'building': {
                'id_building': building.id_building,
                'name_building': building.name_building
            },
            'animals': [
                {
                    'id_animal': animal.id_animal,
                    'name': animal.name
                }
                for animal in animals
            ]
        }

        return Response(result)


# 4. Пустые вольеры
# GET /api/analytics/empty-enclosures/

class EmptyEnclosuresView(APIView):
    permission_classes = [IsZooStaffOrAdmin]

    def get(self, request):
        occupied_enclosures = Enclosure.objects.filter(
            animal_placements__end_placement__isnull=True
        )

        empty_enclosures = (
            Enclosure.objects
            .exclude(id_enclosure__in=occupied_enclosures)
            .select_related('building')
            .order_by('id_enclosure')
        )

        result = [
            {
                'id_enclosure': enclosure.id_enclosure,
                'num_enclosure': enclosure.num_enclosure,
                'type_enclosure': enclosure.type_enclosure,
                'building': {
                    'id_building': enclosure.building.id_building,
                    'name_building': enclosure.building.name_building
                }
            }
            for enclosure in empty_enclosures
        ]

        return Response(result)


# 5. Животные, предоставленные в аренду
# GET /api/analytics/rentals-by-zoo/

class RentalsByZooView(APIView):
    permission_classes = [IsZooStaffOrAdmin]

    def get(self, request):
        rental_stats = (
            AnimalRental.objects
            .filter(direction='OUT')
            .values(
                'partner__id_org',
                'partner__name_org'
            )
            .annotate(
                total_animals=Count('animal', distinct=True),
                total_cost=Sum('cost_rental')
            )
            .order_by('partner__name_org')
        )

        result = [
            {
                'id_org': item['partner__id_org'],
                'name_org': item['partner__name_org'],
                'total_animals': item['total_animals'],
                'total_cost': item['total_cost'] or 0
            }
            for item in rental_stats
        ]

        return Response(result)


# 6. Итоговый отчет по аренде
# GET /api/analytics/rental-report/

class RentalReportView(APIView):
    permission_classes = [IsZooStaffOrAdmin]

    def get(self, request):
        rentals = AnimalRental.objects.filter(direction='OUT')

        # Статистика по классам животных
        class_stats = (
            rentals
            .values('animal__species__animal_class')
            .annotate(
                total_animals=Count('animal', distinct=True),
                total_cost=Sum('cost_rental')
            )
            .order_by('animal__species__animal_class')
        )

        # Статистика по организациям
        zoo_stats = (
            rentals
            .values(
                'partner__id_org',
                'partner__name_org'
            )
            .annotate(
                total_animals=Count('animal', distinct=True),
                total_rental_cost=Sum('cost_rental')
            )
            .order_by('partner__name_org')
        )

        # Общая статистика
        total_stats = rentals.aggregate(
            total_animals=Count('animal', distinct=True),
            total_rental_cost=Sum('cost_rental')
        )

        result = {
            'by_animal_class': [
                {
                    'animal_class': item['animal__species__animal_class'],
                    'total_animals': item['total_animals'],
                    'total_cost': item['total_cost'] or 0
                }
                for item in class_stats
            ],

            'by_zoo': [
                {
                    'id_org': item['partner__id_org'],
                    'name_org': item['partner__name_org'],
                    'total_animals': item['total_animals'],
                    'total_rental_cost': item['total_rental_cost'] or 0
                }
                for item in zoo_stats
            ],

            'overall_totals': {
                'total_animals': total_stats['total_animals'] or 0,
                'total_rental_cost': total_stats['total_rental_cost'] or 0
            }
        }

        return Response(result)


# ============================================================
# Admin user management

from django.contrib.auth import get_user_model
from django.db.models import Q
from rest_framework.exceptions import ValidationError
from .permissions import IsZooAdmin
from .serializers import AdminUserSerializer

User = get_user_model()

class AdminUserViewSet(viewsets.ModelViewSet):
    serializer_class = AdminUserSerializer
    permission_classes = [IsZooAdmin]
    queryset = User.objects.all().order_by('username')
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']

    def get_queryset(self):
        qs = super().get_queryset()
        search = self.request.query_params.get('search', '').strip()
        if search:
            qs = qs.filter(Q(username__icontains=search) | Q(email__icontains=search) | Q(first_name__icontains=search) | Q(last_name__icontains=search))
        return qs

    @staticmethod
    def _admin_count():
        return User.objects.filter(is_active=True).filter(Q(is_superuser=True) | Q(groups__name='Admin')).distinct().count()

    def perform_update(self, serializer):
        target = self.get_object()
        data = serializer.validated_data
        requested_role = data.get('role')
        requested_active = data.get('is_active', target.is_active)
        is_admin = target.is_superuser or target.groups.filter(name='Admin').exists()
        removes_admin = is_admin and target.is_active and (requested_role == 'Staff' or not requested_active)
        if target.pk == self.request.user.pk and removes_admin:
            raise ValidationError('Нельзя отключить или понизить роль собственной учётной записи.')
        if target.is_superuser and requested_role == 'Staff':
            raise ValidationError('Нельзя понизить роль суперпользователя.')
        if removes_admin and self._admin_count() <= 1:
            raise ValidationError('Нельзя отключить последнего активного администратора системы.')
        serializer.save()

    def perform_destroy(self, instance):
        if instance.pk == self.request.user.pk:
            raise ValidationError('Нельзя удалить собственную учётную запись.')
        if instance.is_superuser:
            raise ValidationError('Нельзя удалить суперпользователя через этот интерфейс.')
        if instance.is_active and instance.groups.filter(name='Admin').exists() and self._admin_count() <= 1:
            raise ValidationError('Нельзя удалить последнего активного администратора системы.')
        instance.delete()


# ============================================================
# Zoo System Settings View
class ZooSystemSettingsView(APIView):
    permission_classes = [IsAuthenticated, IsZooAdmin]

    def get(self, request):
        settings = ZooSystemSettings.load()
        return Response(ZooSystemSettingsSerializer(settings).data)

    def patch(self, request):
        settings = ZooSystemSettings.load()
        serializer = ZooSystemSettingsSerializer(settings, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)
