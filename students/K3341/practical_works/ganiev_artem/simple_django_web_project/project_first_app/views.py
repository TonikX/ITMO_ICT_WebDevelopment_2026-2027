from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.mixins import UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_safe, require_http_methods
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import CarForm, OwnerCreationForm
from .models import Car, Owner


@require_safe
@staff_member_required
def owner_list(request):
    owners = Owner.objects.exclude(is_staff=True).order_by("last_name", "first_name", "pk")
    return render(request, "owners.html", {"owners": owners})


@require_safe
@staff_member_required
def owner_detail(request, pk):
    owner = get_object_or_404(Owner.objects.exclude(is_staff=True), pk=pk)
    periods = owner.ownerships.select_related("car").order_by("start_date")
    return render(request, "owner.html", {"owner": owner, "periods": periods})


@require_http_methods(["GET", "HEAD", "POST"])
@staff_member_required
def owner_create(request):
    form = OwnerCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        owner = form.save()
        return redirect("owner-detail", pk=owner.pk)
    return render(request, "object_form.html", {"form": form, "title": "Новый владелец"})


class StaffOnly(UserPassesTestMixin):
    def test_func(self):
        user = self.request.user
        return user.is_active and user.is_staff


class CarList(ListView):
    model = Car
    template_name = "cars.html"
    context_object_name = "cars"
    ordering = ("make", "model", "registration_number")
    paginate_by = 25


class CarDetail(DetailView):
    model = Car
    template_name = "car.html"
    context_object_name = "car"


class CarCreate(StaffOnly, CreateView):
    model = Car
    form_class = CarForm
    template_name = "object_form.html"
    extra_context = {"title": "Новый автомобиль"}

    def get_success_url(self):
        return reverse("car-detail", kwargs={"pk": self.object.pk})


class CarUpdate(StaffOnly, UpdateView):
    model = Car
    form_class = CarForm
    template_name = "object_form.html"
    extra_context = {"title": "Редактирование автомобиля"}

    def get_success_url(self):
        return reverse("car-detail", kwargs={"pk": self.object.pk})


class CarDelete(StaffOnly, DeleteView):
    model = Car
    template_name = "car_confirm_delete.html"
    success_url = reverse_lazy("car-list")
