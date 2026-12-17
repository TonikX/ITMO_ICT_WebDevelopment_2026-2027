from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.mixins import UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from .forms import OwnerForm, CarForm
from .models import CarOwner, Car


def owner_list(request):
    owners = CarOwner.objects.filter(is_superuser=False).order_by('last_name', 'first_name')
    return render(request, 'project_first_app/owner_list.html', {'owners': owners})


@staff_member_required(login_url='login')
def owner_detail(request, owner_id):
    owner = get_object_or_404(CarOwner.objects.prefetch_related('ownerships__car', 'licenses'), pk=owner_id)
    return render(request, 'owner.html', {'owner': owner})


def owner_create(request):
    form = OwnerForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('owner_list')
    return render(request, 'project_first_app/form.html', {'form': form, 'title': 'Создание автовладельца'})


class CarListView(ListView):
    model = Car
    queryset = Car.objects.order_by('registration_number')
    template_name = 'project_first_app/car_list.html'


class CarDetailView(DetailView):
    model = Car
    queryset = Car.objects.prefetch_related('ownerships__owner')
    template_name = 'project_first_app/car_detail.html'


class StaffRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


class CarCreateView(StaffRequiredMixin, CreateView):
    model = Car
    form_class = CarForm
    template_name = 'project_first_app/form.html'
    extra_context = {'title': 'Создание автомобиля'}


class CarUpdateView(StaffRequiredMixin, UpdateView):
    model = Car
    form_class = CarForm
    template_name = 'project_first_app/form.html'
    extra_context = {'title': 'Изменение автомобиля'}


class CarDeleteView(StaffRequiredMixin, DeleteView):
    model = Car
    template_name = 'project_first_app/car_confirm_delete.html'
    success_url = reverse_lazy('car_list')
