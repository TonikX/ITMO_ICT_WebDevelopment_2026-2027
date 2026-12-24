from django.shortcuts import render, get_object_or_404, redirect
from .models import CarOwner, Car
from django.views.generic import ListView, DetailView, UpdateView, CreateView, DeleteView
from django.urls import reverse_lazy
from .forms import CarOwnerForm

def owner_detail(request, owner_id):
    owner = get_object_or_404(CarOwner, pk=owner_id)
    return render(request, 'owner.html', {'owner': owner})

def owner_list(request):
    owners = CarOwner.objects.all()
    return render(request, 'owners_list.html', {'owners': owners})

class CarListView(ListView):
    model = Car
    template_name = 'cars_list.html'


class CarDetailView(DetailView):
    model = Car
    template_name = 'car_detail.html'


class CarUpdateView(UpdateView):
    model = Car
    template_name = 'car_update.html'
    fields = ['license_plate', 'brand', 'model', 'color']
    success_url = reverse_lazy('car_list')

def owner_create(request):
    if request.method == 'POST':
        form = CarOwnerForm(request.POST)

        if form.is_valid():
            user = form.save()
            print(f'Пользователь {user.username} создан, ID: {user.pk}')
            return redirect('owner_list')
        else:
            print('Ошибки формы:', form.errors)
    else:
        form = CarOwnerForm()

    return render(request, 'owner_create.html', {'form': form})

class CarCreateView(CreateView):
    model = Car
    template_name = 'car_create.html'
    fields = ['license_plate', 'brand', 'model', 'color']
    success_url = reverse_lazy('car_list')


class CarDeleteView(DeleteView):
    model = Car
    template_name = 'car_confirm_delete.html'
    success_url = reverse_lazy('car_list')