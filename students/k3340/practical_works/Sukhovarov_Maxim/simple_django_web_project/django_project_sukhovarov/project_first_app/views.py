from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import (
    ListView,
    DetailView,
    UpdateView,
    CreateView,
    DeleteView,
)
from .models import Car
from .forms import OwnerCreationForm, CarForm

Owner = get_user_model()


# Практическая работа 2.1: функциональное представление одного владельца.
def owner_detail(request, owner_id):
    owner = get_object_or_404(Owner, pk=owner_id)
    return render(request, "owner.html", {"owner": owner})


# Практическая работа 2.2: функциональное представление списка владельцев.
def owner_list(request):
    owners = Owner.objects.filter(is_superuser=False).order_by("pk")
    return render(request, "owner_list.html", {"owners": owners})


# Практические работы 2.2–2.3: функциональное создание пользователя.
def owner_create(request):
    form = OwnerCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        owner = form.save()
        return redirect("owner_detail", owner_id=owner.pk)
    return render(request, "owner_form.html", {"form": form})


class CarListView(ListView):
    model = Car
    template_name = "car_list.html"
    context_object_name = "cars"
    ordering = "pk"


class CarDetailView(DetailView):
    model = Car
    template_name = "car_detail.html"
    context_object_name = "car"


class CarCreateView(CreateView):
    model = Car
    form_class = CarForm
    template_name = "car_form.html"
    success_url = reverse_lazy("car_list")
    extra_context = {"heading": "Добавление автомобиля"}


class CarUpdateView(UpdateView):
    model = Car
    form_class = CarForm
    template_name = "car_form.html"
    success_url = reverse_lazy("car_list")
    extra_context = {"heading": "Редактирование автомобиля"}


class CarDeleteView(DeleteView):
    model = Car
    template_name = "car_confirm_delete.html"
    success_url = reverse_lazy("car_list")
