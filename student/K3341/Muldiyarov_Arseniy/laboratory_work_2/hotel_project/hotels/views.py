from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.admin.views.decorators import staff_member_required
from django.core.paginator import Paginator
from django.db.models import Min, Max, Q, Avg
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from .forms import RegisterForm, ReservationForm, ReviewForm
from .models import Hotel, Amenity, Room, RoomType, Reservation, Review


def parse_date(value):
    # из GET-параметра вида 2025-10-01, если кривая дата просто None
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


class HotelListView(ListView):
    model = Hotel
    template_name = 'hotels/hotel_list.html'
    context_object_name = 'hotels'
    paginate_by = 6

    def get_queryset(self):
        qs = Hotel.objects.annotate(min_price=Min('room_types__price'),
                                    max_capacity=Max('room_types__capacity'))
        params = self.request.GET

        q = params.get('q', '').strip()
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(address__icontains=q) | Q(description__icontains=q))

        city = params.get('city')
        if city:
            qs = qs.filter(city=city)

        stars = params.get('stars')
        if stars and stars.isdigit():
            qs = qs.filter(stars__gte=int(stars))

        amenity = params.get('amenity')
        if amenity and amenity.isdigit():
            qs = qs.filter(Q(amenities__id=amenity) | Q(room_types__amenities__id=amenity))

        max_price = params.get('max_price')
        if max_price:
            try:
                qs = qs.filter(min_price__lte=float(max_price))
            except ValueError:
                pass

        guests = params.get('guests')
        if guests and guests.isdigit():
            qs = qs.filter(max_capacity__gte=int(guests))

        sort = params.get('sort')
        if sort == 'price':
            qs = qs.order_by('min_price')
        elif sort == 'price_desc':
            qs = qs.order_by('-min_price')
        elif sort == 'stars':
            qs = qs.order_by('-stars', 'name')
        else:
            qs = qs.order_by('name')
        return qs.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cities'] = Hotel.objects.values_list('city', flat=True).distinct().order_by('city')
        context['amenities'] = Amenity.objects.all()
        context['filters'] = self.request.GET
        return context


def hotel_detail(request, pk):
    hotel = get_object_or_404(Hotel, pk=pk)
    rooms = Room.objects.filter(room_type__hotel=hotel).select_related('room_type')\
        .annotate(rating=Avg('reviews__rating')).order_by('number')

    room_type = request.GET.get('room_type')
    if room_type and room_type.isdigit():
        rooms = rooms.filter(room_type_id=room_type)

    guests = request.GET.get('guests')
    if guests and guests.isdigit():
        rooms = rooms.filter(room_type__capacity__gte=int(guests))

    date_from = parse_date(request.GET.get('date_from'))
    date_to = parse_date(request.GET.get('date_to'))
    if date_from and date_to and date_to > date_from:
        busy = Reservation.objects.filter(date_from__lt=date_to, date_to__gt=date_from)\
            .exclude(status=Reservation.CANCELLED).values_list('room_id', flat=True)
        rooms = rooms.exclude(id__in=busy)

    paginator = Paginator(rooms, 8)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'hotel': hotel,
        'room_types': hotel.room_types.prefetch_related('amenities'),
        'page_obj': page_obj,
        'rooms': page_obj.object_list,
        'filters': request.GET,
    }
    return render(request, 'hotels/hotel_detail.html', context)


def room_detail(request, pk):
    room = get_object_or_404(Room.objects.select_related('room_type__hotel'), pk=pk)
    reviews = room.reviews.select_related('author')
    paginator = Paginator(reviews, 5)
    page_obj = paginator.get_page(request.GET.get('page'))

    # ближайшие занятые даты, чтобы пользователь видел когда номер свободен
    busy = room.reservations.filter(date_to__gte=date.today())\
        .exclude(status=Reservation.CANCELLED).order_by('date_from')

    form = None
    if request.user.is_authenticated:
        form = ReviewForm()

    return render(request, 'hotels/room_detail.html', {
        'room': room,
        'page_obj': page_obj,
        'reviews': page_obj.object_list,
        'busy': busy,
        'form': form,
    })


@login_required
def reserve_room(request, pk):
    room = get_object_or_404(Room, pk=pk)
    reservation = Reservation(user=request.user, room=room)
    if request.method == 'POST':
        form = ReservationForm(request.POST, instance=reservation)
        if form.is_valid():
            form.save()
            messages.success(request, 'Номер забронирован')
            return redirect('my_reservations')
    else:
        initial = {}
        # если пришли с фильтром по датам, подставим их
        if request.GET.get('date_from'):
            initial['date_from'] = request.GET.get('date_from')
        if request.GET.get('date_to'):
            initial['date_to'] = request.GET.get('date_to')
        form = ReservationForm(instance=reservation, initial=initial)
    return render(request, 'hotels/reservation_form.html', {'form': form, 'room': room})


class MyReservationsView(LoginRequiredMixin, ListView):
    template_name = 'hotels/my_reservations.html'
    context_object_name = 'reservations'
    paginate_by = 10

    def get_queryset(self):
        qs = Reservation.objects.filter(user=self.request.user)\
            .select_related('room__room_type__hotel')
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['statuses'] = Reservation.STATUS_CHOICES
        context['filters'] = self.request.GET
        return context


class OwnReservationMixin(LoginRequiredMixin):
    # пользователь может трогать только свои брони и только пока они в статусе "забронировано"
    def get_queryset(self):
        return Reservation.objects.filter(user=self.request.user, status=Reservation.BOOKED)


class ReservationUpdateView(OwnReservationMixin, UpdateView):
    form_class = ReservationForm
    template_name = 'hotels/reservation_form.html'
    success_url = reverse_lazy('my_reservations')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['room'] = self.object.room
        context['editing'] = True
        return context

    def form_valid(self, form):
        messages.success(self.request, 'Бронирование изменено')
        return super().form_valid(form)


class ReservationDeleteView(OwnReservationMixin, DeleteView):
    template_name = 'hotels/reservation_confirm_delete.html'
    success_url = reverse_lazy('my_reservations')

    def form_valid(self, form):
        messages.info(self.request, 'Бронирование удалено')
        return super().form_valid(form)


@login_required
@require_POST
def add_review(request, pk):
    room = get_object_or_404(Room, pk=pk)
    form = ReviewForm(request.POST, instance=Review(room=room, author=request.user))
    if form.is_valid():
        form.save()
        messages.success(request, 'Спасибо за отзыв!')
        return redirect('room_detail', pk=room.pk)
    # если ошибка, показываем страницу номера заново с ошибками
    reviews = room.reviews.select_related('author')
    page_obj = Paginator(reviews, 5).get_page(1)
    busy = room.reservations.filter(date_to__gte=date.today()).exclude(status=Reservation.CANCELLED)
    return render(request, 'hotels/room_detail.html', {
        'room': room, 'page_obj': page_obj, 'reviews': page_obj.object_list,
        'busy': busy, 'form': form,
    })


@login_required
@require_POST
def delete_review(request, pk):
    review = get_object_or_404(Review, pk=pk)
    if review.author != request.user and not request.user.is_staff:
        messages.error(request, 'Можно удалять только свои отзывы')
    else:
        review.delete()
        messages.info(request, 'Отзыв удалён')
    return redirect('room_detail', pk=review.room_id)


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('hotel_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, 'Регистрация прошла успешно')
        return response


@login_required
def guests_last_month(request):
    today = date.today()
    month_ago = today - timedelta(days=30)
    # постояльцы - это те, кого реально заселяли, и проживание пересекается с последним месяцем
    qs = Reservation.objects.filter(
        status__in=[Reservation.CHECKED_IN, Reservation.CHECKED_OUT],
        date_from__lte=today,
        date_to__gte=month_ago,
    ).select_related('user', 'room__room_type__hotel').order_by('-date_from')

    hotel = request.GET.get('hotel')
    if hotel and hotel.isdigit():
        qs = qs.filter(room__room_type__hotel_id=hotel)

    status = request.GET.get('status')
    if status in (Reservation.CHECKED_IN, Reservation.CHECKED_OUT):
        qs = qs.filter(status=status)

    # поиск по фамилии гостя только для админа, обычному пользователю это незачем
    q = request.GET.get('q', '').strip()
    if q and request.user.is_staff:
        qs = qs.filter(Q(user__last_name__icontains=q) | Q(user__first_name__icontains=q)
                       | Q(user__username__icontains=q))

    page_obj = Paginator(qs, 10).get_page(request.GET.get('page'))
    return render(request, 'hotels/guests.html', {
        'page_obj': page_obj,
        'guests': page_obj.object_list,
        'hotels': Hotel.objects.all(),
        'filters': request.GET,
        'month_ago': month_ago,
        'today': today,
        'total': qs.count(),
    })


@staff_member_required
def all_reservations(request):
    qs = Reservation.objects.select_related('user', 'room__room_type__hotel')
    status = request.GET.get('status')
    if status:
        qs = qs.filter(status=status)
    hotel = request.GET.get('hotel')
    if hotel and hotel.isdigit():
        qs = qs.filter(room__room_type__hotel_id=hotel)
    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(Q(user__last_name__icontains=q) | Q(user__username__icontains=q)
                       | Q(room__number__icontains=q))
    page_obj = Paginator(qs, 15).get_page(request.GET.get('page'))
    return render(request, 'hotels/all_reservations.html', {
        'page_obj': page_obj,
        'reservations': page_obj.object_list,
        'hotels': Hotel.objects.all(),
        'statuses': Reservation.STATUS_CHOICES,
        'filters': request.GET,
    })


@staff_member_required
@require_POST
def change_status(request, pk, action):
    r = get_object_or_404(Reservation, pk=pk)
    if action == 'check_in' and r.status == Reservation.BOOKED:
        r.status = Reservation.CHECKED_IN
        r.checked_in_at = timezone.now()
        r.save()
        messages.success(request, f'{r.user} заселён в номер {r.room.number}')
    elif action == 'check_out' and r.status == Reservation.CHECKED_IN:
        r.status = Reservation.CHECKED_OUT
        r.checked_out_at = timezone.now()
        r.save()
        messages.success(request, f'{r.user} выселен из номера {r.room.number}')
    elif action == 'cancel' and r.status == Reservation.BOOKED:
        r.status = Reservation.CANCELLED
        r.save()
        messages.info(request, 'Бронь отменена')
    else:
        messages.error(request, 'Это действие сейчас недоступно')
    return redirect(request.POST.get('next') or 'all_reservations')
