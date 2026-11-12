from django.contrib import messages
from django.contrib.auth import login
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView

from .forms import SignUpForm
from .models import Hotel

class HotelListView(ListView):
    model = Hotel
    template_name = 'hotels/hotel_list.html'

class HotelDetailView(DetailView):
    model = Hotel
    template_name = 'hotels/hotel_detail.html'

class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = 'hotels/signup.html'
    success_url = reverse_lazy('hotels:hotel_list')

    def form_valid(self, form):
        # super().form_valid() сохраняет пользователя (self.object)
        # и возвращает redirect на success_url
        response = super().form_valid(form)
        # сразу входим под новым пользователем, чтобы не вводить пароль ещё раз
        login(self.request, self.object)
        messages.success(self.request, 'Вы зарегистрированы и вошли на сайт.')
        return response
