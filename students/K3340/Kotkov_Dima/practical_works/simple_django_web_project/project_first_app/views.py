from django.contrib.auth import login
from django.shortcuts import render, get_object_or_404, redirect
from .models import Owner, Car


from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)
from django.urls import reverse_lazy
from .forms import OwnerForm, CarForm


def owner(request, pk):
    return render(request, "owner.html", {"owner": get_object_or_404(Owner, pk=pk)})


def owners(request):
    return render(
        request, "list.html", {"owners": Owner.objects.filter(is_superuser=False)}
    )


def create_owner(request):
    form = OwnerForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        person = form.save()
        login(request, person)
        return redirect("owner", pk=person.pk)
    return render(request, "form.html", {"form": form})


class CarList(ListView):
    queryset = Car.objects.order_by("plate")
    template_name = "list.html"


class CarDetail(DetailView):
    model = Car
    template_name = "car.html"


class CarCreate(CreateView):
    model = Car
    form_class = CarForm
    template_name = "form.html"
    success_url = reverse_lazy("cars")


class CarUpdate(UpdateView):
    model = Car
    form_class = CarForm
    template_name = "form.html"
    success_url = reverse_lazy("cars")


class CarDelete(DeleteView):
    model = Car
    template_name = "form.html"
    success_url = reverse_lazy("cars")
