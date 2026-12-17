from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404
from django.urls import path
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Animal, AnimalEnclosure, Department, Enclosure, AnimalLease, Zoo
from .serializers import AnimalSerializer, EnclosureSerializer


def current_placements():
    today = timezone.localdate()
    return AnimalEnclosure.objects.filter(start_date__lte=today).filter(
        Q(end_date__isnull=True) | Q(end_date__gt=today)
    )


@api_view(["GET"])
def department_counts(request):
    departments = Department.objects.annotate(
        animal_count=Count("animals")
    ).order_by("id")
    return Response(list(departments.values("id", "name", "animal_count")))


@api_view(["GET"])
def communal_animals(request):
    placements = current_placements().filter(enclosure__is_communal=True)
    animals = Animal.objects.filter(
        pk__in=placements.values("animal_id")
    ).order_by("id")
    return Response(AnimalSerializer(animals, many=True).data)


@api_view(["GET"])
def same_building(request, animal_id):
    animal = get_object_or_404(Animal, pk=animal_id)
    placements = current_placements()
    building_ids = placements.filter(animal=animal).values(
        "enclosure__building_id"
    )
    neighbors = placements.filter(enclosure__building_id__in=building_ids)
    animals = (
        Animal.objects.filter(pk__in=neighbors.values("animal_id"))
        .exclude(pk=animal.pk)
        .order_by("id")
    )
    return Response(AnimalSerializer(animals, many=True).data)


@api_view(["GET"])
def empty_enclosures(request):
    occupied_ids = current_placements().values("enclosure_id")
    enclosures = Enclosure.objects.exclude(pk__in=occupied_ids).order_by("id")
    return Response(EnclosureSerializer(enclosures, many=True).data)
def lease_metrics():
    return {
        "animal_count": Count("animal", distinct=True),
        "lease_count": Count("id"),
        "total_cost": Sum("cost"),
    }


def format_lease_row(row):
    cost = row["total_cost"]
    row["total_cost"] = format(cost, ".2f") if cost is not None else "0.00"
    return row


def group_leases(leases, *fields):
    rows = leases.values(*fields).annotate(**lease_metrics()).order_by(*fields)
    return [format_lease_row(row) for row in rows]

@api_view(["GET"])
def leasing_zoos(request):
    today = timezone.localdate()

    active_leases = AnimalLease.objects.filter(
        start_date__lte=today,
        end_date__gt=today
    )

    renter_zoo_id = request.query_params.get("renter_zoo")

    if renter_zoo_id:
        if not renter_zoo_id.isdecimal():
            return Response(
                {"detail": "Некорректный идентификатор зоопарка"},
                status=400
            )

        renter = get_object_or_404(
            Zoo,
            pk=int(renter_zoo_id)
        )

        active_leases = active_leases.filter(
            renter_zoo=renter
        )

    return Response(
        group_leases(
            active_leases,
            "owner_zoo_id",
            "owner_zoo__name"
        )
    )

@api_view(["GET"])
def outgoing_leases(request, zoo_id):
    owner = get_object_or_404(Zoo, pk=zoo_id)
    leases = AnimalLease.objects.filter(owner_zoo=owner)

    return Response({
        "owner_zoo": {"id": owner.id, "name": owner.name},
        "by_category": group_leases(leases, "animal__species__category"),
        "by_renter": group_leases(leases, "renter_zoo_id", "renter_zoo__name"),
        "total": format_lease_row(leases.aggregate(**lease_metrics())),
    })

urlpatterns = [
    path("department-counts/", department_counts),
    path("communal-animals/", communal_animals),
    path("same-building/<int:animal_id>/", same_building),
    path("empty-enclosures/", empty_enclosures),
    path("leasing-zoos/", leasing_zoos),
    path("outgoing-leases/<int:zoo_id>/", outgoing_leases),
]