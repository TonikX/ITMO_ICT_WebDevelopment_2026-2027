from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_http_methods, require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import CarForm, OwnerForm
from .models import Car, CarOwner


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


@require_http_methods(["GET", "POST"])
def create_owner(request):
    form = OwnerForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Аккаунт владельца создан.")
        return redirect("practice:owners" if request.user.is_authenticated else "practice:login")
    return render(request, "practice/form.html", {"form": form, "heading": "Новый владелец"})


@require_POST
def sign_out(request):
    logout(request)
    return redirect("practice:login")


class CarList(LoginRequiredMixin, ListView):
    model = Car
    template_name = "practice/cars.html"


class CarDetail(LoginRequiredMixin, DetailView):
    model = Car
    template_name = "practice/car_detail.html"

    def get_queryset(self):
        return super().get_queryset().prefetch_related("ownerships__owner")


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


class CarCreate(StaffRequiredMixin, CreateView):
    model = Car
    form_class = CarForm
    template_name = "practice/form.html"
    extra_context = {"heading": "Новый автомобиль"}
    success_url = reverse_lazy("practice:cars")


class CarUpdate(StaffRequiredMixin, UpdateView):
    model = Car
    form_class = CarForm
    template_name = "practice/form.html"
    extra_context = {"heading": "Редактирование автомобиля"}
    success_url = reverse_lazy("practice:cars")


class CarDelete(StaffRequiredMixin, DeleteView):
    model = Car
    template_name = "practice/car_delete.html"
    success_url = reverse_lazy("practice:cars")
