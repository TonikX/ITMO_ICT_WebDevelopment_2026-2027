from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse_lazy
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)
from .models import Car, CarOwner
from .forms import OwnerForm


@login_required
def owners(request):
    return render(request, "owners.html", {"owners": CarOwner.objects.all()})


@login_required
def owner(request, pk):
    return render(request, "owner.html", {"owner": get_object_or_404(CarOwner, pk=pk)})


def owner_create(request):
    form = OwnerForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("/owners/")
    return render(request, "form.html", {"form": form})


class StaffMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


class CarList(LoginRequiredMixin, ListView):
    model = Car
    template_name = "cars.html"
    context_object_name = "cars"


class CarDetail(LoginRequiredMixin, DetailView):
    model = Car
    template_name = "car.html"


class CarCreate(StaffMixin, CreateView):
    model = Car
    fields = ["registration", "brand", "model", "color"]
    template_name = "form.html"
    success_url = reverse_lazy("cars")


class CarUpdate(StaffMixin, UpdateView):
    model = Car
    fields = ["registration", "brand", "model", "color"]
    template_name = "form.html"
    success_url = reverse_lazy("cars")


class CarDelete(StaffMixin, DeleteView):
    model = Car
    template_name = "confirm_delete.html"
    success_url = reverse_lazy("cars")
