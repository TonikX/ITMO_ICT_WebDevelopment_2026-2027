
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView
from django.views.generic.edit import (
    CreateView,
    UpdateView,
    DeleteView
)
from django.urls import reverse_lazy

from .models import User, Car
from .forms import CarOwnerForm, CarForm


# ==========================================
# ИНФОРМАЦИЯ ОБ АВТОВЛАДЕЛЬЦЕ
# ==========================================

def owner_detail(request, owner_id):

    owner = get_object_or_404(User, pk=owner_id)

    return render(
        request,
        'owner.html',
        {'owner': owner}
    )


# ==========================================
# СПИСОК АВТОВЛАДЕЛЬЦЕВ (FBV)
# ==========================================

def owner_list(request):

    owners = User.objects.all()

    return render(
        request,
        'owner_list.html',
        {'owners': owners}
    )


# ==========================================
# СОЗДАНИЕ АВТОВЛАДЕЛЬЦА (FBV)
# ==========================================

def owner_create(request):

    if request.method == 'POST':

        form = CarOwnerForm(request.POST)

        if form.is_valid():

            form.save()

            return redirect('owner_list')

    else:

        form = CarOwnerForm()

    return render(
        request,
        'owner_form.html',
        {'form': form}
    )


# ==========================================
# СПИСОК АВТОМОБИЛЕЙ (CBV)
# ==========================================

class CarListView(ListView):

    model = Car
    template_name = 'car_list.html'
    context_object_name = 'cars'


# ==========================================
# ИНФОРМАЦИЯ ОБ АВТОМОБИЛЕ (CBV)
# ==========================================

class CarDetailView(DetailView):

    model = Car
    template_name = 'car_detail.html'
    context_object_name = 'car'


# ==========================================
# СОЗДАНИЕ АВТОМОБИЛЯ (CBV)
# ==========================================

class CarCreateView(CreateView):

    model = Car
    form_class = CarForm
    template_name = 'car_form.html'
    success_url = reverse_lazy('car_list')


# ==========================================
# РЕДАКТИРОВАНИЕ АВТОМОБИЛЯ (CBV)
# ==========================================

class CarUpdateView(UpdateView):

    model = Car
    form_class = CarForm
    template_name = 'car_form.html'
    success_url = reverse_lazy('car_list')


# ==========================================
# УДАЛЕНИЕ АВТОМОБИЛЯ (CBV)
# ==========================================

class CarDeleteView(DeleteView):

    model = Car
    template_name = 'car_confirm_delete.html'
    success_url = reverse_lazy('car_list')
