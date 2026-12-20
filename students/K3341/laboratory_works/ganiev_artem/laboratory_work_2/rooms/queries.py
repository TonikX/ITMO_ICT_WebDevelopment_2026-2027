from django.db.models import Q

from .models import Room


def catalog(filters):
    rooms = Room.objects.select_related("building").prefetch_related("features")
    if filters.get("q"):
        text = filters["q"]
        rooms = rooms.filter(Q(code__icontains=text) | Q(name__icontains=text) | Q(description__icontains=text))
    if filters.get("building"):
        rooms = rooms.filter(building=filters["building"])
    if filters.get("feature"):
        rooms = rooms.filter(features=filters["feature"])
    if filters.get("seats"):
        rooms = rooms.filter(capacity__gte=filters["seats"])
    return rooms
