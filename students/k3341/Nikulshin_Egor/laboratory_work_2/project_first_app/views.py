from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, UpdateView, CreateView, DeleteView

from .forms import OwnerForm
from .models import Owner, Car


# FBV: просмотр одного владельца по ID
def owner_detail(request, owner_id):
    owner = get_object_or_404(Owner, id_owner=owner_id)
    ownerships = owner.ownerships.select_related('car').all()

    return render(request, 'project_first_app/owner.html', {
        'owner': owner,
        'ownerships': ownerships,
    })


# FBV: список всех владельцев
def owner_list(request):
    owners = Owner.objects.select_related('user').all()

    return render(request, 'project_first_app/owner_list.html', {
        'owners': owners,
    })


# FBV: создание нового владельца
def owner_create(request):
    if request.method == 'POST':
        form = OwnerForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('owner_list')
    else:
        form = OwnerForm()

    return render(request, 'project_first_app/owner_form.html', {
        'form': form,
    })


# CBV: список всех автомобилей
class CarListView(ListView):
    model = Car
    template_name = 'project_first_app/car_list.html'
    context_object_name = 'cars'


# CBV: просмотр автомобиля по ID
class CarDetailView(DetailView):
    model = Car
    template_name = 'project_first_app/car_detail.html'
    context_object_name = 'car'


# CBV: обновление автомобиля
class CarUpdateView(UpdateView):
    model = Car
    template_name = 'project_first_app/car_form.html'
    fields = ['plate', 'make', 'model', 'color']
    success_url = reverse_lazy('car_list')


# CBV: создание автомобиля
class CarCreateView(CreateView):
    model = Car
    template_name = 'project_first_app/car_form.html'
    fields = ['plate', 'make', 'model', 'color']
    success_url = reverse_lazy('car_list')


# CBV: удаление автомобиля
class CarDeleteView(DeleteView):
    model = Car
    template_name = 'project_first_app/car_confirm_delete.html'
    success_url = reverse_lazy('car_list')
