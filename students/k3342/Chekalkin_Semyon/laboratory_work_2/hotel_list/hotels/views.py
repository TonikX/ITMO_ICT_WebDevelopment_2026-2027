from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .forms import ReservationForm, SignUpForm
from .models import Hotel, Reservation, RoomType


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


# ---------- Бронирование ----------

class ReservationCreateView(LoginRequiredMixin, CreateView):
    """Новая бронь номера выбранного типа: /room-types/<room_type_pk>/book/"""
    form_class = ReservationForm
    template_name = 'hotels/reservation_form.html'
    success_url = reverse_lazy('hotels:my_reservations')

    def dispatch(self, request, *args, **kwargs):
        # тип номера из URL; если такого нет, то 404
        self.room_type = get_object_or_404(
            RoomType.objects.select_related('hotel'), pk=kwargs['room_type_pk'],
        )
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        # передаём тип номера в __init__ формы, чтобы ограничить список номеров
        kwargs = super().get_form_kwargs()
        kwargs['room_type'] = self.room_type
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['room_type'] = self.room_type
        return context

    def form_valid(self, form):
        # пользователя берём из сессии, а не из формы: забронировать «за другого» нельзя
        form.instance.user = self.request.user
        messages.success(self.request, 'Бронь создана.')
        return super().form_valid(form)


class MyReservationsView(LoginRequiredMixin, ListView):
    """Все брони текущего пользователя."""
    template_name = 'hotels/my_reservations.html'

    def get_queryset(self):
        # SELECT ... FROM reservation JOIN room JOIN room_type JOIN hotel WHERE user_id = <я>
        return (
            Reservation.objects
            .filter(user=self.request.user)
            .select_related('room__room_type__hotel')
        )


class ReservationUpdateView(LoginRequiredMixin, UpdateView):
    """Изменение своей брони (только в статусе «Забронирован»)."""
    form_class = ReservationForm
    template_name = 'hotels/reservation_form.html'
    success_url = reverse_lazy('hotels:my_reservations')

    def get_queryset(self):
        # Ищем только среди СВОИХ броней в статусе booked.
        # Чужой или уже заселённой брони тут нет, поэтому UpdateView вернёт 404.
        return Reservation.objects.filter(
            user=self.request.user, status=Reservation.Status.BOOKED,
        ).select_related('room__room_type__hotel')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['room_type'] = self.object.room.room_type
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['room_type'] = self.object.room.room_type
        return context

    def form_valid(self, form):
        messages.success(self.request, 'Бронь изменена.')
        return super().form_valid(form)


class ReservationCancelView(LoginRequiredMixin, View):
    """Отмена брони = «мягкое удаление»: строка остаётся, статус -> cancelled."""
    http_method_names = ['post']   # только POST, как у выхода

    def post(self, request, pk):
        reservation = get_object_or_404(
            Reservation, pk=pk, user=request.user, status=Reservation.Status.BOOKED,
        )
        reservation.status = Reservation.Status.CANCELLED
        reservation.save(update_fields=['status'])
        messages.success(request, 'Бронь отменена.')
        return redirect('hotels:my_reservations')
