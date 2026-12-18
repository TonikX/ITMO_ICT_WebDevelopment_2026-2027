from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import CarOwner


@login_required
def owners(request):
    return render(request, "practice/owners.html", {
        "owners": CarOwner.objects.filter(is_staff=False),
    })


@login_required
def owner_detail(request, pk):
    owner = get_object_or_404(CarOwner.objects.prefetch_related("driving_licenses"), pk=pk)
    periods = owner.ownerships.select_related("car")
    return render(request, "practice/owner_detail.html", {"owner": owner, "periods": periods})


@require_POST
def sign_out(request):
    logout(request)
    return redirect("practice:login")
