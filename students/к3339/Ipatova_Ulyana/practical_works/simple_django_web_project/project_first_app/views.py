from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import CarForm, OwnerCreationForm
from .models import Car, Owner


def owner_detail(request, owner_id):
    owner = get_object_or_404(Owner, pk=owner_id)
    can_view_private = False
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.pk == owner.user_id:
            can_view_private = True
    context = {'owner': owner, 'can_view_private': can_view_private}
    return render(request, 'owner.html', context)


def owner_list(request):
    owners = Owner.objects.all()
    context = {'owners': owners}
    return render(request, 'owner_list.html', context)


def owner_create(request):
    if request.method == 'POST':
        form = OwnerCreationForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                Owner.objects.create(
                    user=user,
                    birth_date=form.cleaned_data['birth_date'],
                    passport_number=form.cleaned_data['passport_number'],
                    address=form.cleaned_data['address'],
                    nationality=form.cleaned_data['nationality'],
                )
            return redirect('owner_list')
    else:
        form = OwnerCreationForm()

    context = {'form': form}
    return render(request, 'owner_create.html', context)


class CarListView(ListView):
    model = Car
    template_name = 'car_list.html'
    context_object_name = 'cars'


class CarDetailView(DetailView):
    model = Car
    template_name = 'car_detail.html'
    context_object_name = 'car'


class CarCreateView(CreateView):
    model = Car
    form_class = CarForm
    template_name = 'car_create.html'
    success_url = reverse_lazy('car_list')


class CarUpdateView(UpdateView):
    model = Car
    template_name = 'car_update.html'
    context_object_name = 'car'
    form_class = CarForm

    def get_success_url(self):
        return reverse('car_detail', kwargs={'pk': self.object.pk})


class CarDeleteView(DeleteView):
    model = Car
    http_method_names = ['get', 'post', 'head', 'options']
    template_name = 'car_delete.html'
    context_object_name = 'car'
    success_url = reverse_lazy('car_list')
