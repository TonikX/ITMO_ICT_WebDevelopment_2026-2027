from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import CarForm, OwnerForm
from .models import Car, CarOwner


def owners(request):
    return render(request, "practice/owners.html", {"owners": CarOwner.objects.order_by("last_name", "pk")})


def owner(request, pk):
    person = get_object_or_404(CarOwner, pk=pk)
    periods = person.ownership_set.select_related("car")
    return render(request, "practice/owner.html", {"owner": person, "periods": periods})


def add_owner(request):
    form = OwnerForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        return redirect("owner", pk=form.save().pk)
    return render(request, "practice/form.html", {"form": form, "title": "Добавить владельца"})


class CarList(ListView):
    model = Car
    template_name = "practice/cars.html"


class CarDetail(DetailView):
    model = Car
    template_name = "practice/car.html"


class CarCreate(CreateView):
    model = Car
    form_class = CarForm
    template_name = "practice/form.html"
    extra_context = {"title": "Добавить автомобиль"}
    success_url = reverse_lazy("car_list")


class CarUpdate(UpdateView):
    model = Car
    form_class = CarForm
    template_name = "practice/form.html"
    extra_context = {"title": "Изменить автомобиль"}
    success_url = reverse_lazy("car_list")


class CarDelete(DeleteView):
    model = Car
    template_name = "practice/confirm.html"
    success_url = reverse_lazy("car_list")
