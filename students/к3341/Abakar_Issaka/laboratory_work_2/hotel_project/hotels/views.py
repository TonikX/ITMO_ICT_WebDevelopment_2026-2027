from datetime import date
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import redirect_to_login
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Exists, Min, OuterRef, Q
from django.shortcuts import render, redirect, get_object_or_404

from .forms import RegisterForm, ReservationForm, ReviewForm
from .models import Hotel, Room, RoomType, Amenity, Reservation

HOTELS_PER_PAGE = 2   # для демонстрации пагинации; можно увеличить
ROOMS_PER_PAGE = 6
REVIEWS_PER_PAGE = 5


def _to_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _to_decimal(value):
    try:
        return Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        return None


def _to_date(value):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


# ---------- регистрация ----------

def register(request):
    if request.user.is_authenticated:
        return redirect('hotel_list')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно. Добро пожаловать!')
            return redirect('hotel_list')
    else:
        form = RegisterForm()
    return render(request, 'hotels/register.html', {'form': form})


# ---------- отели ----------

def hotel_list(request):
    hotels = Hotel.objects.select_related('owner').annotate(
        rooms_count=Count('rooms', distinct=True),
        min_price=Min('rooms__price'),
        avg_rating=Avg('rooms__reviews__rating'),
    )
    q = request.GET.get('q', '').strip()
    city = request.GET.get('city', '').strip()
    if q:
        hotels = hotels.filter(
            Q(name__icontains=q) | Q(address__icontains=q) | Q(description__icontains=q))
    if city:
        hotels = hotels.filter(city=city)

    paginator = Paginator(hotels.order_by('name'), HOTELS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))
    cities = Hotel.objects.order_by('city').values_list('city', flat=True).distinct()
    return render(request, 'hotels/hotel_list.html', {
        'page_obj': page_obj, 'cities': cities, 'q': q, 'city': city,
    })


def hotel_detail(request, pk):
    hotel = get_object_or_404(Hotel.objects.select_related('owner'), pk=pk)
    rooms = hotel.rooms.select_related('room_type').prefetch_related('amenities').annotate(
        avg_rating=Avg('reviews__rating'), reviews_count=Count('reviews'))
    return render(request, 'hotels/hotel_detail.html', {'hotel': hotel, 'rooms': rooms})


# ---------- номера ----------

def room_list(request):
    get = request.GET
    hotel_id = _to_int(get.get('hotel'))
    type_id = _to_int(get.get('type'))
    price_min = _to_decimal(get.get('price_min'))
    price_max = _to_decimal(get.get('price_max'))
    capacity = _to_int(get.get('capacity'))
    amenity_ids = [i for i in (_to_int(x) for x in get.getlist('amenity')) if i]
    check_in = _to_date(get.get('check_in'))
    check_out = _to_date(get.get('check_out'))

    rooms = Room.objects.select_related('hotel', 'room_type').prefetch_related('amenities').annotate(
        avg_rating=Avg('reviews__rating'), reviews_count=Count('reviews'))

    if hotel_id:
        rooms = rooms.filter(hotel_id=hotel_id)
    if type_id:
        rooms = rooms.filter(room_type_id=type_id)
    if price_min is not None:
        rooms = rooms.filter(price__gte=price_min)
    if price_max is not None:
        rooms = rooms.filter(price__lte=price_max)
    if capacity:
        rooms = rooms.filter(capacity__gte=capacity)
    for a_id in amenity_ids:
        rooms = rooms.filter(pk__in=Room.objects.filter(amenities=a_id).values('pk'))
    if check_in and check_out and check_in < check_out:
        busy = Reservation.objects.filter(
            room=OuterRef('pk'),
            status__in=[Reservation.Status.BOOKED, Reservation.Status.CHECKED_IN],
            check_in__lt=check_out, check_out__gt=check_in)
        rooms = rooms.filter(~Exists(busy))

    paginator = Paginator(rooms.order_by('hotel__name', 'number'), ROOMS_PER_PAGE)
    page_obj = paginator.get_page(get.get('page'))
    return render(request, 'hotels/room_list.html', {
        'page_obj': page_obj,
        'hotels': Hotel.objects.order_by('name'),
        'room_types': RoomType.objects.all(),
        'amenities': Amenity.objects.all(),
    })


def room_detail(request, pk):
    room = get_object_or_404(
        Room.objects.select_related('hotel', 'hotel__owner', 'room_type').prefetch_related('amenities'),
        pk=pk)
    res_form = None
    review_form = None

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        action = request.POST.get('action')
        if action == 'reserve':
            res_form = ReservationForm(request.POST, room=room, user=request.user)
            if res_form.is_valid():
                res_form.save()
                messages.success(request, 'Номер забронирован.')
                return redirect('room_detail', pk=room.pk)
        elif action == 'review':
            review_form = ReviewForm(request.POST, room=room, user=request.user)
            if review_form.is_valid():
                review_form.save()
                messages.success(request, 'Спасибо за отзыв!')
                return redirect('room_detail', pk=room.pk)

    if res_form is None:
        res_form = ReservationForm(room=room, user=request.user)
    if review_form is None:
        review_form = ReviewForm(room=room, user=request.user)

    reviews = room.reviews.select_related('author')
    stats = reviews.aggregate(avg=Avg('rating'), n=Count('id'))
    page_obj = Paginator(reviews, REVIEWS_PER_PAGE).get_page(request.GET.get('page'))
    return render(request, 'hotels/room_detail.html', {
        'room': room, 'res_form': res_form, 'review_form': review_form,
        'page_obj': page_obj, 'stats': stats,
    })