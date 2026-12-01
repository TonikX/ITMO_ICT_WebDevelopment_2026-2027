from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import DetailView, ListView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy

from .models import Car, CarOwner
from .forms import CarOwnerCreationForm


def get_owner_info_by_id(request, owner_id):
    owner = get_object_or_404(CarOwner, pk=owner_id)

    context = {
        "owner": owner,
    }

    return render(request, "owner.html", context)

def get_owners_list(request):
    owners = CarOwner.objects.all()

    context = {
        "owners": owners,
    }

    return render(request, "owners_list.html", context)

class CarListView(ListView):
    model = Car
    template_name = "cars_list.html"
    context_object_name = "cars"


class CarDetailView(DetailView):
    model = Car
    template_name = "car_detail.html"
    context_object_name = "car"

class CarCreateView(CreateView):
    model = Car
    fields = [
        "state_number",
        "brand",
        "model",
        "color",
    ]
    template_name = "car_form.html"
    success_url = reverse_lazy("project_first_app:cars_list")

class CarUpdateView(UpdateView):
    model = Car
    fields = [
        "state_number",
        "brand",
        "model",
        "color",
    ]
    template_name = "car_form.html"
    success_url = reverse_lazy("project_first_app:cars_list")

class CarDeleteView(DeleteView):
    model = Car
    template_name = "car_confirm_delete.html"
    success_url = reverse_lazy("project_first_app:cars_list")

def create_owner(request):
    if request.method == "POST":
        form = CarOwnerCreationForm(request.POST)

        if form.is_valid():
            owner = form.save()

            return redirect(
                "project_first_app:owner_detail",
                owner_id=owner.id,
            )
    else:
        form = CarOwnerCreationForm()

    context = {
        "form": form,
    }

    return render(request, "owner_form.html", context)

