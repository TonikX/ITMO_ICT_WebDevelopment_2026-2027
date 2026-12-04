"""Представления практических работ 2.1–2.3.

FBV (функциональные) — список владельцев, создание владельца.
CBV (классовые) — список автомобилей, детальная страница, создание,
редактирование и удаление автомобиля.
"""

from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import CarForm, OwnerForm
from .models import Car, CarOwner


# ------------------------------------------------------- FBV: владельцы
def owner_list(request):
    """Практика 2.2, задание 2.1: вывод всех владельцев функционально."""
    owners = CarOwner.objects.all()
    return render(request, 'owners/owner_list.html', {'owners': owners})


def owner_create(request):
    """Практика 2.2, задание 3.1: форма ввода владельца функционально."""
    if request.method == 'POST':
        form = OwnerForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('owner_list')
    else:
        form = OwnerForm()
    return render(request, 'owners/owner_form.html', {'form': form})


# ------------------------------------------------------ CBV: автомобили
class CarList(ListView):
    """Практика 2.2, задание 2.2: список автомобилей на основе классов."""
    model = Car
    template_name = 'cars/car_list.html'
    context_object_name = 'cars'


class CarDetail(DetailView):
    """Практика 2.2, задание 2.2: вывод автомобиля по id."""
    model = Car
    template_name = 'cars/car_detail.html'
    context_object_name = 'car'


class CarCreate(CreateView):
    """Практика 2.2, задание 3.2: создание автомобиля на основе классов."""
    model = Car
    form_class = CarForm
    template_name = 'cars/car_form.html'
    success_url = reverse_lazy('car_list')


class CarUpdate(UpdateView):
    """Практика 2.2, задание 3.2: обновление автомобиля."""
    model = Car
    form_class = CarForm
    template_name = 'cars/car_form.html'
    success_url = reverse_lazy('car_list')


class CarDelete(DeleteView):
    """Практика 2.2, задание 3.2: удаление автомобиля."""
    model = Car
    template_name = 'cars/car_confirm_delete.html'
    success_url = reverse_lazy('car_list')
