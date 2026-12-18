from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import OwnerCreationForm, CarForm
from .models import Car, User


def owner_list(request):
    owners = User.objects.filter(is_superuser=False).prefetch_related("ownerships__car")
    return render(request, "project_first_app/owner_list.html", {"owners": owners})

def owner_detail(request, pk):
    owner = get_object_or_404(User, pk=pk)
    ownerships = owner.ownerships.select_related("car")

    context = {
        "owner": owner,
        "ownerships": ownerships,
    }
    return render(request, "project_first_app/owner_detail.html", context)

def owner_create(request):
    if request.method == "POST":
        form = OwnerCreationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("project_first_app:owner_list")
    else:
        form = OwnerCreationForm()

    return render(request, "project_first_app/owner_form.html", {"form": form},)

class CarListView(ListView):
    model = Car
    template_name = "project_first_app/car_list.html"
    context_object_name = "cars"


class CarDetailView(DetailView):
    model = Car
    template_name = "project_first_app/car_detail.html"
    context_object_name = "car"

class CarCreateView(CreateView):
    model = Car
    form_class = CarForm
    template_name = "project_first_app/car_form.html"
    success_url = reverse_lazy("project_first_app:car_list")

class CarUpdateView(UpdateView):
    model = Car
    form_class = CarForm
    template_name = "project_first_app/car_form.html"
    success_url = reverse_lazy("project_first_app:car_list")


class CarDeleteView(DeleteView):
    model = Car
    template_name = "project_first_app/car_confirm_delete.html"
    success_url = reverse_lazy("project_first_app:car_list")

