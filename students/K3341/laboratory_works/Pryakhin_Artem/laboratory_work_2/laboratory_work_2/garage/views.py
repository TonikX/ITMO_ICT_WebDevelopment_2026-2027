from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import LoginView, LogoutView
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import DetailView, ListView, CreateView, UpdateView, DeleteView
from .forms import CarForm, OwnershipForm, UserRegistrationForm
from .models import Car, Ownership, User

def owner_list(request):
    query = request.GET.get("q", "").strip()
    owners = User.objects.filter(is_active=True)
    if query:
        owners = owners.filter(
            Q(username__icontains=query)
            | Q(first_name__icontains=query)
            | Q(last_name__icontains=query)
            | Q(passport_number__icontains=query)
            | Q(nationality__icontains=query)
        )
    paginator = Paginator(owners.order_by("last_name", "first_name"), 8)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "garage/owner_list.html", {"page_obj": page_obj, "query": query})

def owner_detail(request, pk):
    owner = get_object_or_404(User, pk=pk, is_active=True)
    return render(request, "garage/owner_detail.html", {"owner": owner})

class CarListView(ListView):
    model = Car
    template_name = "garage/car_list.html"
    context_object_name = "cars"
    paginate_by = 8

    def get_queryset(self):
        queryset = Car.objects.prefetch_related("ownership_records__owner").all()
        query = self.request.GET.get("q", "").strip()
        brand = self.request.GET.get("brand", "").strip()
        year = self.request.GET.get("year", "").strip()
        if query:
            queryset = queryset.filter(
                Q(brand__icontains=query)
                | Q(model_name__icontains=query)
                | Q(registration_number__icontains=query)
                | Q(vin__icontains=query)
            )
        if brand:
            queryset = queryset.filter(brand__iexact=brand)
        if year.isdigit():
            queryset = queryset.filter(year=int(year))
        return queryset.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["query"] = self.request.GET.get("q", "")
        context["selected_brand"] = self.request.GET.get("brand", "")
        context["selected_year"] = self.request.GET.get("year", "")
        context["brands"] = Car.objects.order_by().values_list("brand", flat=True).distinct()
        return context

class CarDetailView(DetailView):
    model = Car
    template_name = "garage/car_detail.html"
    context_object_name = "car"

class StaffRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("login")
        if not request.user.is_staff:
            messages.error(request, "У вас нет прав для выполнения этого действия.")
            return redirect("car_list")
        return super().dispatch(request, *args, **kwargs)

class CarCreateView(StaffRequiredMixin, CreateView):
    model = Car
    form_class = CarForm
    template_name = "garage/form.html"
    success_url = reverse_lazy("car_list")
    extra_context = {"page_title": "Добавить автомобиль"}

class CarUpdateView(StaffRequiredMixin, UpdateView):
    model = Car
    form_class = CarForm
    template_name = "garage/form.html"
    success_url = reverse_lazy("car_list")
    extra_context = {"page_title": "Редактировать автомобиль"}

class CarDeleteView(StaffRequiredMixin, DeleteView):
    model = Car
    template_name = "garage/car_confirm_delete.html"
    success_url = reverse_lazy("car_list")

class OwnershipCreateView(StaffRequiredMixin, CreateView):
    model = Ownership
    form_class = OwnershipForm
    template_name = "garage/form.html"
    success_url = reverse_lazy("car_list")
    extra_context = {"page_title": "Назначить владельца"}

def register(request):
    if request.user.is_authenticated:
        return redirect("car_list")
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Регистрация успешно завершена.")
            return redirect("car_list")
    else:
        form = UserRegistrationForm()
    return render(request, "garage/register.html", {"form": form})

class CustomLoginView(LoginView):
    template_name = "garage/login.html"

class CustomLogoutView(LogoutView):
    next_page = reverse_lazy("car_list")
