from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.forms import UserCreationForm
from django.forms import modelform_factory
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .models import Car, Owner, User


OwnerForm = modelform_factory(Owner, fields=("first_name", "last_name", "birth_date", "account"))


class PracticeUserForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "passport_number", "home_address", "nationality")


@staff_member_required(login_url="login")
def owners(request, pk=None):
    entries = Owner.objects.select_related("account").prefetch_related("cars").order_by("pk")
    if pk is not None:
        entries = [get_object_or_404(entries, pk=pk)]
    return render(request, "practice/owners.html", {"owners": entries})


@staff_member_required(login_url="login")
def owner_create(request):
    form = OwnerForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        return redirect("practice-owner", pk=form.save().pk)
    return render(request, "practice/form.html", {"form": form, "title": "Новый владелец"})


@staff_member_required(login_url="login")
def user_create(request):
    form = PracticeUserForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("practice-owners")
    return render(request, "practice/form.html", {"form": form, "title": "Новый пользователь"})


class CarsBase:
    model = Car
    fields = ("plate", "brand", "model", "color")
    success_url = reverse_lazy("practice-cars")

    @method_decorator(staff_member_required(login_url="login"))
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)


class Cars(CarsBase, ListView):
    template_name = "practice/cars.html"
    ordering = "plate"


class CarDetail(CarsBase, DetailView):
    template_name = "practice/car.html"


class CarCreate(CarsBase, CreateView):
    template_name = "practice/form.html"


class CarUpdate(CarsBase, UpdateView):
    template_name = "practice/form.html"


class CarDelete(CarsBase, DeleteView):
    template_name = "practice/car_delete.html"
