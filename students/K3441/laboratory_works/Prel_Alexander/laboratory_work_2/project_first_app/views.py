from django.contrib import messages
from django.contrib.auth import login, logout
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .forms import RegistrationForm, OwnerCreationForm, CarForm
from .models import User, Car
from .permissions import staff_required, StaffRequiredMixin
from .search import text_search


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Регистрация завершена.")
        return redirect("home")
    return render(
        request, "form.jinja", {"form": form, "title": "Регистрация", "button": "Создать аккаунт"}
    )


@require_POST
def logout_user(request):
    logout(request)
    return redirect("home")


@staff_required
def owner_list(request):
    owners = User.objects.filter(is_car_owner=True)
    query = request.GET.get("q", "").strip()
    if query:
        owners = text_search(owners, query, "first_name", "last_name", "username")
    return render(
        request,
        "practice/owners.jinja",
        {"page_obj": Paginator(owners, 6).get_page(request.GET.get("page")), "q": query},
    )


@staff_required
def owner_detail(request, owner_id):
    owner = get_object_or_404(
        User.objects.filter(is_car_owner=True).prefetch_related(
            "driver_licenses", "ownerships__car"
        ),
        pk=owner_id,
    )
    return render(request, "owner.html", {"owner": owner})


@staff_required
def owner_create(request):
    form = OwnerCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        owner = form.save()
        messages.success(request, "Автовладелец создан через функциональное представление.")
        return redirect("practice:owner_detail", owner_id=owner.pk)
    return render(
        request,
        "form.jinja",
        {"form": form, "title": "Новый автовладелец", "button": "Создать пользователя"},
    )


class CarListView(StaffRequiredMixin, ListView):
    model = Car
    template_name = "practice/cars.jinja"
    paginate_by = 6

    def get_queryset(self):
        query = self.request.GET.get("q", "").strip()
        cars = super().get_queryset()
        if query:
            cars = text_search(cars, query, "brand", "model_name", "license_plate")
        color = self.request.GET.get("color", "").strip()
        return text_search(cars, color, "color", exact=True) if color else cars


class CarDetailView(StaffRequiredMixin, DetailView):
    model = Car
    template_name = "practice/car.jinja"

    def get_queryset(self):
        return super().get_queryset().prefetch_related("ownerships__owner")


class CarCreateView(StaffRequiredMixin, CreateView):
    model = Car
    form_class = CarForm
    template_name = "form.jinja"
    success_url = reverse_lazy("practice:car_list")
    extra_context = {"title": "Новый автомобиль", "button": "Добавить"}


class CarUpdateView(StaffRequiredMixin, UpdateView):
    model = Car
    form_class = CarForm
    template_name = "form.jinja"
    success_url = reverse_lazy("practice:car_list")
    extra_context = {"title": "Редактирование автомобиля", "button": "Сохранить"}


class CarDeleteView(StaffRequiredMixin, DeleteView):
    model = Car
    template_name = "confirm_delete.jinja"
    success_url = reverse_lazy("practice:car_list")
    extra_context = {
        "title": "Удаление автомобиля",
        "cancel_url": reverse_lazy("practice:car_list"),
    }
