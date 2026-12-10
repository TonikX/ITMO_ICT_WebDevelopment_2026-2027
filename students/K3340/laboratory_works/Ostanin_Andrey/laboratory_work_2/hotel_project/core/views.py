from datetime import timedelta
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .forms import BookingForm, ReviewForm, UserRegisterForm
from .models import Booking, Hotel, Review, Room

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Аккаунт {username} создан! Теперь вы можете войти.')
            login(request, user)
            return redirect('hotel_list')
    else:
        form = UserRegisterForm()
    return render(request, 'core/register.html', {'form': form}, using='jinja2')

def logout_view(request):
    logout(request)
    return redirect('hotel_list')

def hotel_list(request):
    query = request.GET.get('q', '')
    hotels = Hotel.objects.all()
    if query:
        hotels = hotels.filter(name__icontains=query) | hotels.filter(address__icontains=query)

    paginator = Paginator(hotels, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'core/hotel_list.html',
        {'page_obj': page_obj, 'query': query},
        using='jinja2',
    )

def hotel_detail(request, hotel_id):
    hotel = get_object_or_404(Hotel, id=hotel_id)
    rooms = hotel.rooms.all()
    reviews = Review.objects.filter(room__hotel=hotel).select_related('user', 'room')

    # Фильтр по типу номера
    room_type = request.GET.get('type', '')
    if room_type:
        rooms = rooms.filter(room_type=room_type)

    return render(
        request,
        'core/hotel_detail.html',
        {'hotel': hotel, 'rooms': rooms, 'reviews': reviews, 'room_type': room_type},
        using='jinja2',
    )

@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).select_related('room__hotel')
    return render(request, 'core/my_bookings.html', {'bookings': bookings}, using='jinja2')

@login_required
def create_booking(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.room = room
            booking.save()
            messages.success(request, 'Бронь создана!')
            return redirect('my_bookings')
    else:
        form = BookingForm()
    return render(
        request,
        'core/booking_form.html',
        {'form': form, 'room': room},
        using='jinja2',
    )

@login_required
def edit_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    if request.method == 'POST':
        form = BookingForm(request.POST, instance=booking)
        if form.is_valid():
            form.save()
            messages.success(request, 'Бронь обновлена!')
            return redirect('my_bookings')
    else:
        form = BookingForm(instance=booking)
    return render(
        request,
        'core/booking_form.html',
        {'form': form, 'room': booking.room, 'booking': booking},
        using='jinja2',
    )

@login_required
def delete_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    if request.method == 'POST':
        booking.delete()
        messages.success(request, 'Бронь удалена.')
    return redirect('my_bookings')

@login_required
def add_review(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    user_bookings = Booking.objects.filter(user=request.user, room=room).order_by('-check_in')

    selected_booking = None
    booking_id = request.GET.get('booking_id')
    if booking_id:
        selected_booking = get_object_or_404(Booking, id=booking_id, user=request.user, room=room)
    elif user_bookings.count() == 1:
        selected_booking = user_bookings.first()

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.room = room
            review.save()
            messages.success(request, 'Отзыв добавлен!')
            return redirect('hotel_detail', hotel_id=room.hotel.id)
    else:
        initial = {}
        if selected_booking:
            initial = {'stay_check_in': selected_booking.check_in,
                       'stay_check_out': selected_booking.check_out}
        form = ReviewForm(initial=initial)
        if selected_booking:
            form.fields['stay_check_in'].widget.attrs['readonly'] = True
            form.fields['stay_check_out'].widget.attrs['readonly'] = True

    return render(
        request, 'core/review_form.html',
        {'form': form, 'room': room, 'user_bookings': user_bookings, 'selected_booking': selected_booking},
        using='jinja2',
    )


@login_required
def recent_guests(request):
    if not request.user.is_staff:
        messages.error(request, 'Доступ запрещен.')
        return redirect('hotel_list')

    one_month_ago = timezone.now().date() - timedelta(days=30)
    bookings = (
        Booking.objects.filter(check_in__gte=one_month_ago)
        .select_related('user', 'room__hotel')
        .order_by('-check_in')
    )

    # Фильтрация по отелю
    hotel_id = request.GET.get('hotel_id')
    hotels = Hotel.objects.all()
    if hotel_id:
        bookings = bookings.filter(room__hotel_id=hotel_id)

    # Пагинация
    paginator = Paginator(bookings, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        'core/recent_guests.html',
        {
            'page_obj': page_obj,
            'hotels': hotels,
            'hotel_id': hotel_id,
        },
        using='jinja2',
    )


@login_required
def change_booking_status(request, booking_id):
    if not request.user.is_staff:
        messages.error(request, 'Доступ запрещен.')
        return redirect('hotel_list')
    
    booking = get_object_or_404(Booking, id=booking_id)
    
    # Переключение статусов
    if booking.status == 'pending':
        booking.status = 'checked_in'
        status_text = 'заселен'
    elif booking.status == 'checked_in':
        booking.status = 'checked_out'
        status_text = 'выселен'
    else:
        booking.status = 'pending'
        status_text = 'возвращен в ожидание'
    
    booking.save()
    messages.success(request, f'Гость {booking.user.username} {status_text}.')
    return redirect('recent_guests')