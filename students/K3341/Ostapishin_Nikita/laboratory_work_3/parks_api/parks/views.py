from datetime import date
from django.db.models import Count, Q
from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import (
    Company,
    Decorator,
    Site,
    Zone,
    Species,
    Plant,
    Employee,
    CareAssignment,
    WateringRule,
)
from .serializers import (
    CompanySerializer,
    DecoratorSerializer,
    SiteSerializer,
    SiteDetailSerializer,
    ZoneSerializer,
    SpeciesSerializer,
    PlantSerializer,
    PlantDetailSerializer,
    EmployeeSerializer,
    CareAssignmentSerializer,
    WateringRuleSerializer,
)


class CompanyViewSet(viewsets.ModelViewSet):
    queryset = Company.objects.all().order_by("id")
    serializer_class = CompanySerializer


class DecoratorViewSet(viewsets.ModelViewSet):
    queryset = Decorator.objects.all().order_by("id")
    serializer_class = DecoratorSerializer


class SiteViewSet(viewsets.ModelViewSet):
    queryset = Site.objects.all().order_by("id")
    def get_serializer_class(self):
        if self.action == "retrieve":
            return SiteDetailSerializer
        return SiteSerializer


class ZoneViewSet(viewsets.ModelViewSet):
    queryset = Zone.objects.all().order_by("id")
    serializer_class = ZoneSerializer


class SpeciesViewSet(viewsets.ModelViewSet):
    queryset = Species.objects.all().order_by("id")
    serializer_class = SpeciesSerializer


class PlantViewSet(viewsets.ModelViewSet):
    queryset = Plant.objects.all().order_by("id")

    def get_serializer_class(self):
        if self.action == "retrieve":
            return PlantDetailSerializer
        return PlantSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.all().order_by("id")
    serializer_class = EmployeeSerializer


class CareAssignmentViewSet(viewsets.ModelViewSet):
    queryset = CareAssignment.objects.all().order_by("id")
    serializer_class = CareAssignmentSerializer


class WateringRuleViewSet(viewsets.ModelViewSet):
    queryset = WateringRule.objects.all().order_by("id")
    serializer_class = WateringRuleSerializer


@api_view(["GET"])
def site_counts(request):
    return Response(
        {
            "serviced": Site.objects.filter(is_serviced=True).count(),
            "unserviced": Site.objects.filter(is_serviced=False).count(),
        }
    )


@api_view(["GET"])
def employee_counts(request):
    employees = (
        Employee.objects.annotate(
            site_count=Count("care_assignments__plant__zone__site", distinct=True)
        )
        .values("id", "name", "site_count")
        .order_by("id")
    )
    return Response(list(employees))


@api_view(["GET"])
def coworkers(request):
    employee = request.GET.get("employee", "")
    if not employee.isdigit() or not Employee.objects.filter(pk=employee).exists():
        return Response({"error": "Выберите сотрудника"}, status=400)
    sites = CareAssignment.objects.filter(employee_id=employee).values_list(
        "plant__zone__site_id", flat=True
    )
    employees = (
        Employee.objects.filter(care_assignments__plant__zone__site_id__in=sites)
        .exclude(pk=employee)
        .distinct()
    )
    return Response(EmployeeSerializer(employees, many=True).data)


@api_view(["GET"])
def popular_species(request):
    species = list(
        Species.objects.annotate(
            count=Count("plants", filter=Q(plants__zone__site__is_serviced=True))
        )
        .filter(count__gt=0)
        .order_by("-count")
        .values("name", "count")
    )
    if not species:
        return Response([])
    maximum = species[0]["count"]
    return Response([item for item in species if item["count"] == maximum])


@api_view(["GET"])
def employee_plants(request):
    try:
        start = date.fromisoformat(request.GET.get("start", ""))
        end = date.fromisoformat(request.GET.get("end", ""))
        if start > end:
            raise ValueError
    except ValueError:
        return Response({"error": "Укажите правильные даты начала и конца"}, status=400)
    rows = (
        CareAssignment.objects.filter(date__range=(start, end))
        .values(
            "employee_id",
            "employee__name",
            "plant__zone__site_id",
            "plant__zone__site__name",
        )
        .annotate(count=Count("plant", distinct=True))
        .order_by(
            "employee_id",
            "employee__name",
            "plant__zone__site_id",
            "plant__zone__site__name",
        )
    )
    return Response(list(rows))


@api_view(["GET"])
def plant_report(request):
    plants = Plant.objects.filter(zone__site__is_serviced=True)
    rows = (
        plants.values(
            "zone__site_id",
            "zone__site__name",
            "species__life_form",
            "species_id",
            "species__name",
        )
        .annotate(count=Count("id"))
        .order_by("zone__site__name", "species__life_form", "species__name")
    )
    totals = (
        Site.objects.filter(is_serviced=True)
        .annotate(total=Count("zones__plants"))
        .values("id", "name", "total")
        .order_by("id")
    )
    return Response(
        {"rows": list(rows), "sites": list(totals), "total": plants.count()}
    )
