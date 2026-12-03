from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_http_methods
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import CarForm, OwnerForm
from .models import Car, Owner


def owner_list(request):
    owners = Owner.objects.all()
    return render(request, "owner_list.html", {"owners": owners})


@require_http_methods(["GET", "POST"])
def owner_create(request):
    form = OwnerForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        owner = form.save()
        messages.success(request, "Владелец добавлен.")
        return redirect(owner)
    return render(request, "model_form.html", {
        "form": form,
        "page_title": "Добавить владельца",
        "submit_label": "Добавить владельца",
        "cancel_url": reverse_lazy("owner_list"),
    })


def owner_detail(request, owner_id):
    try:
        owner = Owner.objects.prefetch_related("licenses", "ownerships__car").get(pk=owner_id)
    except Owner.DoesNotExist:
        raise Http404("Владелец с таким номером не найден.") from None
    return render(request, "owner.html", {"owner": owner})


class CarListView(ListView):
    model = Car
    template_name = "car_list.html"
    context_object_name = "cars"


class CarDetailView(DetailView):
    queryset = Car.objects.prefetch_related("ownerships__owner")
    template_name = "car_detail.html"
    context_object_name = "car"


class CarCreateView(SuccessMessageMixin, CreateView):
    model = Car
    form_class = CarForm
    template_name = "model_form.html"
    success_message = "Автомобиль добавлен."
    extra_context = {
        "page_title": "Добавить автомобиль",
        "submit_label": "Добавить автомобиль",
        "cancel_url": reverse_lazy("car_list"),
    }


class CarUpdateView(SuccessMessageMixin, UpdateView):
    model = Car
    form_class = CarForm
    template_name = "model_form.html"
    success_message = "Изменения сохранены."
    extra_context = {
        "page_title": "Редактировать автомобиль",
        "submit_label": "Сохранить изменения",
        "cancel_url": reverse_lazy("car_list"),
    }


class CarDeleteView(DeleteView):
    model = Car
    http_method_names = ["get", "post", "head", "options"]
    template_name = "car_confirm_delete.html"
    context_object_name = "car"
    success_url = reverse_lazy("car_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Автомобиль удалён.")
        return response
