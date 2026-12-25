from decimal import Decimal

from django.db import IntegrityError, transaction
from django.db.models import Count, Exists, F, OuterRef, Q, Subquery, Sum
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404
from django.utils.timezone import localdate
from rest_framework import serializers, viewsets
from rest_framework.decorators import api_view
from rest_framework.exceptions import NotFound
from rest_framework.renderers import BrowsableAPIRenderer, JSONRenderer
from rest_framework.response import Response

from . import models
from . import serializers as output


class ZooViewSet(viewsets.ModelViewSet):
    renderer_classes = (JSONRenderer, BrowsableAPIRenderer)

    def handle_exception(self, exc):
        if isinstance(exc, models.Animal.DoesNotExist):
            exc = NotFound()
        if isinstance(exc, IntegrityError):
            cause = exc.__cause__
            detail = "Запись конфликтует со связанными данными или ограничениями базы."
            if getattr(cause, "sqlstate", None) == "23514":
                detail = cause.diag.message_primary
            exc = serializers.ValidationError({"detail": detail})
        return super().handle_exception(exc)

    @transaction.atomic
    def perform_destroy(self, instance):
        instance.delete()


class AnimalViewSet(ZooViewSet):
    queryset = models.Animal.objects.order_by("pk").prefetch_related(
        "staff", "cage_stays", "diet_history", "winter_trips", "hibernations", "rentals"
    )
    serializer_class = output.AnimalSerializer


class DepartmentViewSet(ZooViewSet):
    queryset = models.Department.objects.order_by("pk").prefetch_related("cages")
    serializer_class = output.DepartmentSerializer


def register_catalog(router, prefix, serializer):
    model = serializer.Meta.model
    view = type(
        f"{model.__name__}ViewSet",
        (ZooViewSet,),
        {"queryset": model.objects.order_by("pk"), "serializer_class": serializer},
    )
    router.register(prefix, view, basename=prefix)


def current_stays():
    today = localdate()
    incoming = current_rentals(models.Rental.Direction.INCOMING, today).filter(
        animal_id=OuterRef("animal_id")
    )
    outgoing = current_rentals(models.Rental.Direction.OUTGOING, today).filter(
        animal_id=OuterRef("animal_id")
    )
    wintering = models.WinterTrip.objects.filter(
        animal_id=OuterRef("animal_id"), leave_date__lte=today
    ).filter(Q(return_date__gt=today) | Q(return_date__isnull=True))
    return (
        models.CageStay.objects.filter(start_date__lte=today, animal__arrival_date__lte=today)
        .filter(Q(end_date__gt=today) | Q(end_date__isnull=True))
        .filter(Q(animal__owned_since__lte=today) | Exists(incoming))
        .filter(~Exists(outgoing), ~Exists(wintering))
    )


def current_rentals(direction, today):
    return models.Rental.objects.filter(
        direction=direction, start_date__lte=today, end_date__gt=today
    ).order_by()


@api_view(["GET"])
def department_counts(request):
    counts = (
        current_stays()
        .filter(department_id=OuterRef("pk"))
        .order_by()
        .values("department_id")
        .annotate(total=Count("animal_id"))
        .values("total")
    )
    rows = (
        models.Department.objects.annotate(animal_count=Coalesce(Subquery(counts), 0))
        .values("id", "name", "animal_count")
        .order_by("name", "id")
    )
    return Response(list(rows))


@api_view(["GET"])
def shared_cage_animals(request):
    rows = (
        current_stays()
        .filter(shared=True)
        .values("animal_id", "department_id", name=F("animal__name"), cage_code=F("cage__code"))
        .order_by("department_id", "cage_code", "animal_id")
    )
    return Response(list(rows))


@api_view(["GET"])
def building_neighbors(request, pk):
    get_object_or_404(models.Animal, pk=pk)
    stays = current_stays()
    building = stays.filter(animal_id=pk).values_list("cage__building_id", flat=True).first()
    if building is None:
        return Response([])
    rows = (
        stays.filter(cage__building_id=building)
        .exclude(animal_id=pk)
        .values("animal_id", name=F("animal__name"), building_id=F("cage__building_id"))
        .order_by("animal_id")
    )
    return Response(list(rows))


@api_view(["GET"])
def empty_cages(request):
    occupied = current_stays().filter(cage_id=OuterRef("pk"))
    rows = (
        models.Cage.objects.filter(~Exists(occupied))
        .values(
            "id", "code", department_name=F("department__name"), building_name=F("building__name")
        )
        .order_by("department_name", "code")
    )
    return Response(list(rows))


def rental_totals(rentals, *group_fields, **aliases):
    return (
        rentals.values(*group_fields, **aliases)
        .annotate(animal_count=Count("animal_id"), total_cost=Sum("cost"))
        .order_by(*group_fields, *aliases)
    )


def rental_amounts(row):
    return {**row, "total_cost": format(row["total_cost"], ".2f")}


@api_view(["GET"])
def incoming_rentals(request):
    rows = rental_totals(
        current_rentals(models.Rental.Direction.INCOMING, localdate()),
        "zoo_id",
        zoo_name=F("zoo__name"),
        city=F("zoo__city"),
    )
    return Response([rental_amounts(row) for row in rows])


@api_view(["GET"])
def outgoing_rentals(request):
    rows = list(
        rental_totals(
            current_rentals(models.Rental.Direction.OUTGOING, localdate()),
            "zoo_id",
            zoo_name=F("zoo__name"),
            city=F("zoo__city"),
            animal_group=F("animal__department__name"),
        )
    )
    by_zoo = {}
    by_group = {}
    total = {"animal_count": 0, "total_cost": Decimal(0)}
    for row in rows:
        zoo = by_zoo.setdefault(
            row["zoo_id"],
            {
                "zoo_id": row["zoo_id"],
                "zoo_name": row["zoo_name"],
                "city": row["city"],
                "animal_count": 0,
                "total_cost": Decimal(0),
            },
        )
        group = by_group.setdefault(
            row["animal_group"],
            {
                "animal_group": row["animal_group"],
                "animal_count": 0,
                "total_cost": Decimal(0),
            },
        )
        for subtotal in (zoo, group, total):
            subtotal["animal_count"] += row["animal_count"]
            subtotal["total_cost"] += row["total_cost"]
    return Response(
        {
            "by_zoo_and_group": [rental_amounts(row) for row in rows],
            "by_zoo": [rental_amounts(row) for row in by_zoo.values()],
            "by_group": [rental_amounts(by_group[name]) for name in sorted(by_group)],
            "total": rental_amounts(total),
        }
    )
