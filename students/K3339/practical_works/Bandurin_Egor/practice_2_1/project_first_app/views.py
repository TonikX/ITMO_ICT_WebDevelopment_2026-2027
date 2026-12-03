from django.http import Http404
from django.shortcuts import render

from .models import Owner


def owner_detail(request, owner_id):
    try:
        owner = Owner.objects.prefetch_related("licenses", "ownerships__car").get(pk=owner_id)
    except Owner.DoesNotExist:
        raise Http404("Владелец с таким номером не найден.") from None
    return render(request, "owner.html", {"owner": owner})
