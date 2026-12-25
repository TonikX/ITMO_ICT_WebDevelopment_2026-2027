from decimal import Decimal

from django.db.models import Count, Exists, OuterRef, Q, Sum
from django.db.models.deletion import ProtectedError
from django.utils import timezone
from djoser.views import TokenCreateView, TokenDestroyView, UserViewSet
from rest_framework import permissions, serializers, viewsets
from rest_framework.decorators import api_view
from rest_framework.exceptions import MethodNotAllowed
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.reverse import reverse

from . import models
from . import serializers as data


def post_form(request, description):
    # В браузере DRF отрисует форму. Для клиентов JSON операция остаётся POST.
    if request.accepted_renderer.format != "api":
        raise MethodNotAllowed("GET")
    return Response({"detail": description})


class RegistrationView(UserViewSet):
    def get_permissions(self):
        if self.action == "form":
            return [permissions.AllowAny()]
        return super().get_permissions()

    def form(self, request):
        return post_form(request, "Для регистрации заполните форму ниже и нажмите POST.")


class TokenLoginView(TokenCreateView):
    def get(self, request):
        return post_form(request, "Введите имя пользователя и пароль, затем нажмите POST для получения токена.")


class TokenLogoutView(TokenDestroyView):
    def get(self, request):
        return post_form(request, "Нажмите POST, чтобы отозвать токен текущего пользователя.")


def affected_animals(record):
    """Заблокировать исходные карточки до изменения или удаления связей."""
    if isinstance(record, models.Employee):
        if record.role != models.Employee.Role.KEEPER:
            return []
        ids = record.assignments.values("animal_id")
    elif isinstance(record, (models.Placement, models.DietAssignment, models.Lease, models.AnimalEmployee)):
        ids = [record.animal_id]
    else:
        return []
    return list(models.Animal.objects.select_for_update().filter(pk__in=ids).order_by("pk"))


def check_assignments(animals, record):
    # При ошибке ATOMIC_REQUESTS откатит изменение вместе с каскадными удалениями.
    today = data.active_on(timezone.localdate())
    for animal in animals:
        if isinstance(record, (models.Employee, models.AnimalEmployee)):
            if animal.employees.filter(role=models.Employee.Role.KEEPER).count() < 2:
                raise serializers.ValidationError({"detail": f"{animal} — нужно не менее двух смотрителей."})
        if isinstance(record, models.DietAssignment) and not animal.diet_assignments.filter(today).exists():
            raise serializers.ValidationError({"detail": "У животного должен остаться действующий рацион."})
        if isinstance(record, (models.Placement, models.Lease)):
            leases = animal.leases.filter(today)
            if animal.ownership == models.Animal.Ownership.LEASED and not leases.filter(
                direction=models.Lease.Direction.INCOMING
            ).exists():
                raise serializers.ValidationError({"detail": "Нужен действующий договор входящей аренды."})
            if not animal.placements.filter(today).exists() and not leases.filter(
                direction=models.Lease.Direction.OUTGOING
            ).exists():
                raise serializers.ValidationError({"detail": "У животного должен остаться вольер или исходящая аренда."})


class ZooRecordViewSet(viewsets.ModelViewSet):
    def get_queryset(self):
        queryset = self.serializer_class.Meta.model.objects.order_by("id")
        if self.action in {"update", "partial_update", "destroy"}:
            queryset = queryset.select_for_update()
        return queryset

    @classmethod
    def for_serializer(cls, serializer):
        return type(serializer.Meta.model.__name__ + "ViewSet", (cls,), {"serializer_class": serializer})

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return [permissions.IsAuthenticated()]
        return [permissions.IsAdminUser()]

    def perform_update(self, serializer):
        animals = affected_animals(serializer.instance)
        record = serializer.save()
        check_assignments(animals, record)

    def perform_destroy(self, instance):
        animals = affected_animals(instance)
        try:
            instance.delete()
        except ProtectedError:
            raise serializers.ValidationError({"detail": "Сначала удалите или измените связанные записи."})
        check_assignments(animals, instance)


class DepartmentViewSet(ZooRecordViewSet):
    serializer_class = data.DepartmentSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "retrieve":
            return queryset.prefetch_related("enclosures")
        return queryset

    def get_serializer_class(self):
        if self.action == "retrieve":
            return data.DepartmentDetailSerializer
        return self.serializer_class


class AnimalViewSet(ZooRecordViewSet):
    serializer_class = data.AnimalSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "retrieve":
            return queryset.prefetch_related("employees")
        return queryset

    def get_serializer_class(self):
        if self.action == "create":
            return data.AnimalCreateSerializer
        if self.action == "retrieve":
            return data.AnimalDetailSerializer
        return self.serializer_class


class EmployeeViewSet(ZooRecordViewSet):
    serializer_class = data.EmployeeSerializer

    def get_permissions(self):
        return [permissions.IsAdminUser()]


def report_date(request):
    serializer = data.ReportDateSerializer(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data["date"]


def active_placements(date):
    return models.Placement.objects.filter(start_date__lte=date).filter(
        Q(end_date__isnull=True) | Q(end_date__gte=date)
    )


def active_leases(date, direction):
    return models.Lease.objects.filter(direction=direction, start_date__lte=date, end_date__gte=date)


def lease_totals():
    return {
        "animal_count": Count("animal", distinct=True),
        "total_cost": Sum("total_cost", default=Decimal("0.00")),
    }


def totals_by_zoo(leases):
    rows = leases.values("zoo_id", "zoo__name").annotate(**lease_totals()).order_by("zoo__name", "zoo_id")
    return data.LeaseZooTotalSerializer(rows, many=True).data


@api_view(["GET"])
def department_counts(request):
    rows = models.Department.objects.annotate(animal_count=Count("animals")).order_by("name", "id")
    return Response(list(rows.values("id", "name", "animal_count")))


@api_view(["GET"])
def shared_animals(request):
    date = report_date(request)
    placements = active_placements(date).filter(enclosure__shared=True)
    animals = models.Animal.objects.filter(pk__in=placements.values("animal_id")).order_by("id")
    return Response(data.AnimalSerializer(animals, many=True).data)


@api_view(["GET"])
def building_neighbors(request, pk):
    date = report_date(request)
    animal = get_object_or_404(models.Animal, pk=pk)
    placements = active_placements(date)
    building = placements.filter(animal=animal).values_list("enclosure__building_id", flat=True).first()
    if building is None:
        return Response([])
    neighbors = placements.filter(enclosure__building_id=building).exclude(animal=animal)
    animals = models.Animal.objects.filter(pk__in=neighbors.values("animal_id")).order_by("id")
    return Response(data.AnimalSerializer(animals, many=True).data)


@api_view(["GET"])
def empty_enclosures(request):
    date = report_date(request)
    occupants = active_placements(date).filter(enclosure_id=OuterRef("pk"))
    enclosures = models.Enclosure.objects.filter(~Exists(occupants)).order_by("id")
    return Response(data.EnclosureSerializer(enclosures, many=True).data)


@api_view(["GET"])
def incoming_leases(request):
    date = report_date(request)
    leases = active_leases(date, models.Lease.Direction.INCOMING)
    return Response({"date": date, "by_zoo": totals_by_zoo(leases)})


@api_view(["GET"])
def outgoing_leases(request):
    date = report_date(request)
    leases = active_leases(date, models.Lease.Direction.OUTGOING)
    rows = leases.values("animal__group_name").annotate(**lease_totals()).order_by("animal__group_name")
    return Response({
        "date": date,
        "by_group": data.LeaseGroupTotalSerializer(rows, many=True).data,
        "by_zoo": totals_by_zoo(leases),
        "total": data.LeaseTotalSerializer(leases.aggregate(**lease_totals())).data,
    })


@api_view(["GET"])
def report_index(request):
    names = ["department-counts", "shared-animals", "empty-enclosures", "incoming-leases", "outgoing-leases"]
    links = {name: reverse(name, request=request) for name in names}
    placed = active_placements(timezone.localdate()).filter(enclosure__building__isnull=False)
    animal_id = placed.order_by("animal_id").values_list("animal_id", flat=True).first()
    if animal_id is None:
        animal_id = models.Animal.objects.order_by("pk").values_list("pk", flat=True).first()
    if animal_id is None:
        links["building-neighbors"] = reverse("zoo-ui", request=request) + "#neighbors-form"
    else:
        links["building-neighbors"] = reverse("building-neighbors", args=[animal_id], request=request)
    return Response(links)
