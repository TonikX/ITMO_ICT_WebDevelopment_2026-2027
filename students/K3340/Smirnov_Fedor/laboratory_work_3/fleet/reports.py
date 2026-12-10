from collections import defaultdict

from django.db.models import Count, Q

from .models import BusType, Driver, DriverClass, WorkSchedule, years_between
from .serializers import RouteSerializer


def drivers_per_class(day):
    working = Q(drivers__experience_from__lte=day) & (Q(drivers__dismissed_on__isnull=True) | Q(drivers__dismissed_on__gt=day))
    return DriverClass.objects.order_by("pk").values("class_number").annotate(drivers=Count("drivers", filter=working))


def fleet_report(day):
    types = BusType.objects.order_by("pk").annotate(bus_count=Count(
        "buses", filter=Q(buses__retired_on__isnull=True) | Q(buses__retired_on__gt=day)
    ))
    shifts = (WorkSchedule.objects.filter(date=day, result=WorkSchedule.Result.OPERATED)
              .select_related("actual_bus", "actual_driver", "route").order_by("route__route_number", "pk"))

    routes_by_type = defaultdict(dict)
    durations = {}
    for shift in shifts:
        bus, driver, route = shift.actual_bus, shift.actual_driver, shift.route
        routes = routes_by_type[bus.bus_type_id]
        if route.pk not in routes:
            routes[route.pk] = {**RouteSerializer(route).data, "buses": {}, "drivers": {}}
            durations[route.pk] = route.duration_minutes
        row = routes[route.pk]
        row["buses"][bus.pk] = {"bus_id": bus.pk, "plate": bus.plate}
        name = " ".join(filter(None, (driver.last_name, driver.first_name, driver.middle_name)))
        row["drivers"][driver.pk] = {"employee_number": driver.pk, "name": name}

    groups = []
    for bus_type in types:
        routes = list(routes_by_type[bus_type.pk].values())
        for row in routes:
            row["buses"] = list(row["buses"].values())
            row["drivers"] = list(row["drivers"].values())
        groups.append({"type": bus_type.name, "capacity": bus_type.capacity, "bus_count": bus_type.bus_count, "routes": routes})

    staff = list(Driver.objects.filter(Q(dismissed_on__isnull=True) | Q(dismissed_on__gt=day), experience_from__lte=day))
    count = len(staff)
    return {
        "date": day, "bus_types": groups, "driver_count": count,
        "average_age": round(sum(years_between(d.birth_date, day) for d in staff) / count, 2) if count else None,
        "average_experience": round(sum(years_between(d.experience_from, day) for d in staff) / count, 2) if count else None,
        "total_duration_minutes": sum(durations.values()),
    }
