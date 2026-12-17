from decimal import Decimal, InvalidOperation

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.views.decorators.http import require_POST
from django.contrib.admin.views.decorators import staff_member_required
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from django.core.paginator import Paginator

from .models import Hotel, Room, Booking, Review
from .forms import RegisterForm, BookingForm, ReviewForm
from .services import report_period, transition_stay


def hotel_list(request):
    hotels = Hotel.objects.prefetch_related('rooms__reviews__user').order_by('name', 'pk')

    search = request.GET.get('search', '')
    if search:
        hotels = hotels.filter(
            Q(name__icontains=search) |
            Q(address__icontains=search)
        )

    capacity = request.GET.get('capacity', '')
    max_price = request.GET.get('max_price', '')
    room_filters = {}
    if capacity:
        try:
            value = int(capacity)
            if value > 0:
                room_filters['rooms__capacity__gte'] = value
        except ValueError:
            pass
    if max_price:
        try:
            value = Decimal(max_price)
            if value.is_finite() and value >= 0:
                room_filters['rooms__price__lte'] = value
        except InvalidOperation:
            pass
    if room_filters:
        hotels = hotels.filter(**room_filters).distinct()
    params = request.GET.copy()
    params.pop('page', None)

    paginator = Paginator(hotels, 5)
    page = request.GET.get('page')
    hotels = paginator.get_page(page)

    return render(request, 'hotels/hotel_list.html', {
        'hotels': hotels,
        'search': search,
        'capacity': capacity,
        'max_price': max_price,
        'filter_query': params.urlencode(),
    })


def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('hotel_list')
    else:
        form = RegisterForm()

    return render(request, 'hotels/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            return redirect('hotel_list')
    else:
        form = AuthenticationForm()

    return render(request, 'hotels/login.html', {'form': form})


@require_POST
def logout_view(request):
    logout(request)
    return redirect('hotel_list')


class BookingDatesMixin:
    """Общая проверка пересечений для CreateView и UpdateView."""

    @transaction.atomic
    def form_valid(self, form):
        booking = form.instance
        Room.objects.select_for_update().get(pk=booking.room_id)
        if booking.pk:
            current = get_object_or_404(Booking.objects.select_for_update(), pk=booking.pk)
            if current.status != Booking.Status.RESERVED:
                raise PermissionDenied('После заселения бронирование изменяет сотрудник.')
        try:
            booking.full_clean()
        except ValidationError as error:
            form.add_error(None, '; '.join(error.messages))
            return self.form_invalid(form)
        response = super().form_valid(form)
        messages.success(self.request, self.success_message)
        return response


class BookRoomView(LoginRequiredMixin, BookingDatesMixin, CreateView):
    model = Booking
    form_class = BookingForm
    template_name = 'hotels/book_room.html'
    success_url = reverse_lazy('my_bookings')
    success_message = 'Номер успешно забронирован.'

    def get_room(self):
        if not hasattr(self, 'room'):
            self.room = get_object_or_404(Room, pk=self.kwargs['room_id'])
        return self.room

    def get_context_data(self, **kwargs):
        return super().get_context_data(room=self.get_room(), **kwargs)

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.room = self.get_room()
        return super().form_valid(form)


class MyBookingsView(LoginRequiredMixin, ListView):
    model = Booking
    template_name = 'hotels/my_bookings.html'
    context_object_name = 'bookings'

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).select_related(
            'room', 'room__hotel'
        ).order_by('-check_in')


class OwnBookingMixin(LoginRequiredMixin):
    model = Booking
    pk_url_kwarg = 'booking_id'

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user, status=Booking.Status.RESERVED).select_related('room__hotel')


class EditBookingView(OwnBookingMixin, BookingDatesMixin, UpdateView):
    form_class = BookingForm
    template_name = 'hotels/edit_booking.html'
    success_url = reverse_lazy('my_bookings')
    success_message = 'Бронирование изменено.'


class CancelBookingView(OwnBookingMixin, DeleteView):
    template_name = 'hotels/booking_confirm_delete.html'
    success_url = reverse_lazy('my_bookings')

    @transaction.atomic
    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        Room.objects.select_for_update().get(pk=self.object.room_id)
        self.object = get_object_or_404(self.get_queryset().select_for_update(), pk=self.object.pk)
        self.object.delete()
        messages.success(request, 'Бронирование отменено.')
        return redirect(self.success_url)


@login_required
def add_review(request, room_id):
    room = get_object_or_404(Room, id=room_id)

    form = ReviewForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        review = form.save(commit=False)
        review.room = room
        review.user = request.user
        review.save()

        messages.success(request, 'Отзыв добавлен.')
        return redirect('hotel_list')

    return render(request, 'hotels/add_review.html', {
        'room': room,
        'form': form,
    })


@staff_member_required(login_url='login')
def guest_report(request):
    start, end = report_period()
    bookings = Booking.objects.filter(
        checked_in_at__lte=end,
    ).filter(
        Q(checked_out_at__gte=start) | Q(checked_out_at__isnull=True)
    ).exclude(checked_in_at__isnull=True).select_related('user', 'room__hotel').order_by('room__hotel__name', 'checked_in_at', 'pk')
    selected_hotel = request.GET.get('hotel', '')
    if selected_hotel:
        if selected_hotel.isdecimal():
            bookings = bookings.filter(room__hotel_id=int(selected_hotel))
        else:
            bookings = bookings.none()
    return render(request, 'hotels/guest_report.html', {
        'bookings': bookings, 'hotels': Hotel.objects.order_by('name', 'pk'),
        'period_start': start, 'period_end': end, 'selected_hotel': selected_hotel,
    })


@staff_member_required(login_url='login')
def staff_bookings(request):
    bookings = Booking.objects.select_related('user', 'room__hotel').order_by('check_in', 'pk')
    page = Paginator(bookings, 20).get_page(request.GET.get('page'))
    return render(request, 'hotels/staff_bookings.html', {
        'bookings': page, 'page_obj': page,
        'can_manage': request.user.has_perm('hotels.change_booking'),
    })


@require_POST
@staff_member_required(login_url='login')
def change_stay(request, booking_id):
    if not request.user.has_perm('hotels.change_booking'):
        raise PermissionDenied
    get_object_or_404(Booking, pk=booking_id)
    try:
        transition_stay(booking_id, request.POST.get('action'))
    except ValidationError as error:
        messages.error(request, '; '.join(error.messages))
    else:
        messages.success(request, 'Статус проживания изменён.')
    return redirect('staff_bookings')
