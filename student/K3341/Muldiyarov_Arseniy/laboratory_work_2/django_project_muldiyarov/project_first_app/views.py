import datetime

from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, UpdateView, CreateView, DeleteView

from .forms import OwnerForm, CarForm
from .models import CarOwner, Car


def example_view(request):
    now = datetime.datetime.now()
    html = f'<p>Текущее время: {now}</p>'
    return HttpResponse(html)


# ---------- владельцы (функциональные представления) ----------

def owner_detail(request, owner_id):
    owner = get_object_or_404(CarOwner, pk=owner_id)
    return render(request, 'owner.html', {'owner': owner})


def owner_list(request):
    context = {}
    context['owners'] = CarOwner.objects.all().order_by('last_name')
    return render(request, 'owner_list.html', context)


def owner_create(request):
    if request.method == 'POST':
        form = OwnerForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('owner_list')
    else:
        form = OwnerForm()
    return render(request, 'owner_form.html', {'form': form})


# ---------- автомобили (представления на классах) ----------

class CarListView(ListView):
    model = Car
    template_name = 'project_first_app/car_list.html'


class CarDetailView(DetailView):
    model = Car
    template_name = 'project_first_app/car_detail.html'


class CarCreateView(CreateView):
    model = Car
    form_class = CarForm
    template_name = 'project_first_app/car_form.html'
    success_url = reverse_lazy('car_list')


class CarUpdateView(UpdateView):
    model = Car
    form_class = CarForm
    template_name = 'project_first_app/car_form.html'
    success_url = reverse_lazy('car_list')


class CarDeleteView(DeleteView):
    model = Car
    template_name = 'project_first_app/car_confirm_delete.html'
    success_url = reverse_lazy('car_list')
