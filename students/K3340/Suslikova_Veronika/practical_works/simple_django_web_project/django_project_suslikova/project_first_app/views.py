from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from accounts.models import User
from .forms import CarForm, UserRegistrationForm
from .models import Car


def owner_list(request):
    owners = User.objects.filter(is_superuser=False).order_by("last_name", "first_name")
    return render(request, "owner_list.html", {"owners": owners})


def owner_create(request):
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("owner_list")
    else:
        form = UserRegistrationForm()
    return render(request, "owner_form.html", {"form": form})


def owner_detail(request, owner_id):
    owner = get_object_or_404(User, pk=owner_id, is_superuser=False)
    return render(request, "owner.html", {"owner": owner})


class CarListView(ListView):
    model = Car
    template_name = "car_list.html"
    context_object_name = "cars"
    ordering = ("registration_number",)


class CarCreateView(CreateView):
    model = Car
    form_class = CarForm
    template_name = "car_form.html"
    success_url = reverse_lazy("car_list")


class CarDetailView(DetailView):
    model = Car
    template_name = "car_detail.html"
    context_object_name = "car"


class CarUpdateView(UpdateView):
    model = Car
    form_class = CarForm
    template_name = "car_form.html"
    success_url = reverse_lazy("car_list")


class CarDeleteView(DeleteView):
    model = Car
    template_name = "car_confirm_delete.html"
    success_url = reverse_lazy("car_list")
