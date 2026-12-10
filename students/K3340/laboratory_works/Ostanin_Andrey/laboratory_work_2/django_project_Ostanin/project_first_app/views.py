from django.shortcuts import redirect, render, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import UserCreateForm
from .models import Car, User

# 2. CBV: Вывод всех автомобилей
class CarListView(ListView):
    model = Car
    template_name = 'car_list.html'
    context_object_name = 'cars'

# 3. CBV: Вывод одного автомобиля по ID
class CarDetailView(DetailView):
    model = Car
    template_name = 'car_detail.html'
    context_object_name = 'car'

# 4. CBV: Обновление автомобиля
class CarUpdateView(UpdateView):
    model = Car
    fields = ['mark', 'model', 'color', 'license_plate']
    template_name = 'car_update.html'
    success_url = reverse_lazy('car_list')


# 2. CBV Создание автомобиля
class CarCreateView(CreateView):
    model = Car
    fields = ['mark', 'model', 'color', 'license_plate']
    template_name = 'car_create.html'
    # reverse_lazy используется, потому что URL вычисляется при загрузке класса, а не при вызове
    success_url = reverse_lazy('car_list')

# 3. CBV Удаление автомобиля
class CarDeleteView(DeleteView):
    model = Car
    template_name = 'car_delete.html'
    success_url = reverse_lazy('car_list')


# ==========================================
# ЗАДАНИЕ: FBV — список всех пользователей (владельцев)
# ==========================================
def user_list_view(request):
    users = User.objects.all()
    return render(request, 'user_list.html', {'users': users})


# ==========================================
# ЗАДАНИЕ: CBV — создание пользователя
# ==========================================
class UserCreateView(CreateView):
    model = User
    form_class = UserCreateForm  # используем нашу кастомную форму
    template_name = 'user_create.html'
    success_url = reverse_lazy('user_list')
