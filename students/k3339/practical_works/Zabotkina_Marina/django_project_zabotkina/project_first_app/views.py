from django.http import Http404
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .forms import CarOwnerForm, CarForm
from .models import CarOwner, Car

def home(request):
    return render(request, "home.html")

def owner_detail(request, owner_id):
    try:
        owner = CarOwner.objects.get(pk=owner_id)
    except CarOwner.DoesNotExist:
        raise Http404("CarOwner does not exist")
    return render(request, "owner.html", {"owner": owner})


def owner_list(request):
    owners = CarOwner.objects.all()
    return render(request, "owner_list.html", {"owners": owners})


def owner_create(request):
    form = CarOwnerForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("owner_list")
    return render(request, "owner_create.html", {"form": form})


class CarListView(ListView):
    model = Car
    template_name = "car_list.html"


class CarDetailView(DetailView):
    model = Car
    template_name = "car_detail.html"


class CarCreateView(CreateView):
    model = Car
    form_class = CarForm
    template_name = "car_form.html"
    success_url = reverse_lazy("car_list")


class CarUpdateView(UpdateView):
    model = Car
    form_class = CarForm
    template_name = "car_form.html"
    success_url = reverse_lazy("car_list")


class CarDeleteView(DeleteView):
    model = Car
    template_name = "car_confirm_delete.html"
    success_url = reverse_lazy("car_list")