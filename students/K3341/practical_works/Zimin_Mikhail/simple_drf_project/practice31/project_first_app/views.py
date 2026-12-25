from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import CarForm, CarOwnerForm
from .models import Car, CarOwner


def owner_detail(request, owner_id):
    owner = get_object_or_404(CarOwner.objects.select_related("user"), pk=owner_id)
    return render(request, "owner.html", {"owner": owner})

def owner_list(request):
    owners = CarOwner.objects.select_related("user").order_by(
        "user__last_name", "user__first_name", "id"
    )
    return render(request, "owner_list.html", {"owners": owners})

class CarListView(ListView):
    model = Car
    template_name = "car_list.html"
    context_object_name = "cars"
    ordering = "plate_number"


class CarDetailView(DetailView):
    model = Car
    template_name = "car_detail.html"
    context_object_name = "car"

class CarUpdateView(UpdateView):
    model = Car
    form_class = CarForm
    template_name = "car_form.html"

    def get_success_url(self):
        return reverse("car_detail", args=[self.object.pk])

class CarCreateView(CreateView):
    model = Car
    form_class = CarForm
    template_name = "car_form.html"

    def get_success_url(self):
        return reverse("car_detail", args=[self.object.pk])

class CarDeleteView(DeleteView):
    model = Car
    template_name = "car_confirm_delete.html"
    success_url = reverse_lazy("car_list")

def owner_create(request):
    if request.method == "POST":
        form = CarOwnerForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                owner = CarOwner.objects.create(user=user)
            return redirect("owner_detail", owner_id=owner.pk)
    else:
        form = CarOwnerForm()

    return render(request, "owner_form.html", {"form": form})
