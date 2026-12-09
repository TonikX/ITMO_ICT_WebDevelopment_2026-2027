from datetime import timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q, Avg
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from project_first_app.permissions import staff_required
from project_first_app.search import text_search
from .models import Hotel, Room, Booking, Review
from .forms import RoomFilterForm, BookingForm, ReviewForm


def room_list(request):
    form = RoomFilterForm(request.GET)
    rooms = (
        Room.objects.select_related("hotel")
        .prefetch_related("amenities")
        .annotate(average_rating=Avg("reviews__rating"))
    )
    if form.is_valid():
        data = form.cleaned_data
        if data["q"]:
            rooms = text_search(rooms, data["q"], "hotel__name", "hotel__city", "description")
        for field in ["hotel", "room_type"]:
            if data[field]:
                rooms = rooms.filter(**{field: data[field]})
        if data["guests"]:
            rooms = rooms.filter(capacity__gte=data["guests"])
        if data["max_price"]:
            rooms = rooms.filter(price__lte=data["max_price"])
        if data["amenity"]:
            rooms = rooms.filter(amenities=data["amenity"])
        if data["check_in"] and data["check_out"]:
            occupied = Booking.objects.filter(
                check_in__lt=data["check_out"], check_out__gt=data["check_in"]
            ).values("room_id")
            rooms = rooms.exclude(pk__in=occupied)
    else:
        rooms = rooms.none()
    rooms = rooms.order_by("hotel__name", "number", "pk")
    return render(
        request,
        "hotels/catalog.jinja",
        {"form": form, "page_obj": Paginator(rooms, 6).get_page(request.GET.get("page"))},
    )


def room_detail(request, pk):
    room = get_object_or_404(
        Room.objects.select_related("hotel").prefetch_related("amenities"), pk=pk
    )
    reviews = room.reviews.select_related("user")
    return render(
        request,
        "hotels/room.jinja",
        {
            "room": room,
            "page_obj": Paginator(reviews, 5).get_page(request.GET.get("page")),
            "average_rating": reviews.aggregate(value=Avg("rating"))["value"],
        },
    )


@login_required
def booking_create(request, room_id):
    room = get_object_or_404(Room.objects.select_related("hotel"), pk=room_id)
    booking = Booking(room=room, user=request.user, price_per_night=room.price)
    form = BookingForm(
        request.POST or None,
        instance=booking,
        initial={
            "check_in": timezone.localdate(),
            "check_out": timezone.localdate() + timedelta(days=1),
        },
    )
    return booking_response(
        request, form, "Бронирование номера", "Номер забронирован. Цена за ночь зафиксирована."
    )


def booking_response(request, form, title, success_message):
    if request.method == "POST" and form.is_valid():
        try:
            form.save()
        except ValidationError as error:
            form.add_error(None, " ".join(error.messages))
        else:
            messages.success(request, success_message)
            return redirect("hotels:my_bookings")
    return render(
        request,
        "hotels/booking_form.jinja",
        {
            "form": form,
            "room": form.instance.room,
            "title": title,
            "booking": form.instance,
        },
    )


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).select_related("room__hotel")
    query = request.GET.get("q", "").strip()
    if query:
        bookings = text_search(bookings, query, "room__hotel__name", "room__hotel__city")
    status = request.GET.get("status", "")
    if status in dict(Booking.STATUSES):
        bookings = bookings.filter(status=status)
    return render(
        request,
        "hotels/bookings.jinja",
        {
            "page_obj": Paginator(bookings, 6).get_page(request.GET.get("page")),
            "statuses": Booking.STATUSES,
            "q": query,
            "status": status,
        },
    )


@login_required
def booking_edit(request, pk):
    booking = get_object_or_404(
        Booking.objects.select_related("room__hotel"),
        pk=pk,
        user=request.user,
        status=Booking.BOOKED,
    )
    form = BookingForm(request.POST or None, instance=booking)
    return booking_response(request, form, "Изменение бронирования", "Бронирование обновлено.")


@login_required
def booking_delete(request, pk):
    with transaction.atomic():
        booking = get_object_or_404(
            Booking.objects.select_for_update().select_related("room__hotel"),
            pk=pk,
            user=request.user,
            status=Booking.BOOKED,
        )
        if request.method == "POST":
            booking.delete()
            messages.success(request, "Бронирование удалено. Номер снова доступен на эти даты.")
            return redirect("hotels:my_bookings")
    return render(request, "hotels/booking_delete.jinja", {"booking": booking})


@login_required
def review_create(request, room_id):
    room = get_object_or_404(Room, pk=room_id)
    form = ReviewForm(request.POST or None, instance=Review(room=room, user=request.user))
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Отзыв опубликован.")
        return redirect("hotels:room_detail", pk=room.pk)
    return render(
        request,
        "form.jinja",
        {"form": form, "title": "Отзыв: {}".format(room), "button": "Опубликовать отзыв"},
    )


def filtered_staff_bookings(request, queryset):
    query = request.GET.get("q", "").strip()
    if query:
        queryset = text_search(
            queryset, query, "user__first_name", "user__last_name", "user__username"
        )
    hotel_id = request.GET.get("hotel", "")
    # Невалидное значение не приводит к ошибке преобразования в integer.
    if hotel_id:
        queryset = (
            queryset.filter(room__hotel_id=hotel_id)
            if hotel_id.isascii() and hotel_id.isdigit() and len(hotel_id) < 19
            else queryset.none()
        )
    return queryset


@staff_required
def staff_bookings(request):
    bookings = filtered_staff_bookings(
        request, Booking.objects.select_related("user", "room__hotel")
    )
    status = request.GET.get("status", "")
    if status in dict(Booking.STATUSES):
        bookings = bookings.filter(status=status)
    return render(
        request,
        "hotels/staff_bookings.jinja",
        {
            "page_obj": Paginator(bookings, 10).get_page(request.GET.get("page")),
            "hotels": Hotel.objects.all(),
            "statuses": Booking.STATUSES,
            "today": timezone.localdate(),
        },
    )


@staff_required
@require_POST
def change_status(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    action = request.POST.get("action")
    if action not in [Booking.CHECKED_IN, Booking.CHECKED_OUT]:
        messages.error(request, "Неизвестное действие.")
    else:
        booking.status = action
        try:
            booking.save()
        except ValidationError as error:
            messages.error(request, " ".join(error.messages))
        else:
            messages.success(
                request, "Состояние обновлено: {}.".format(booking.get_status_display())
            )
    return redirect("hotels:staff_bookings")


@staff_required
def guests_report(request):
    end = timezone.now()
    start = end - timedelta(days=30)
    guests = Booking.objects.filter(checked_in_at__lte=end).filter(
        Q(checked_out_at__isnull=True) | Q(checked_out_at__gte=start)
    )
    guests = filtered_staff_bookings(
        request, guests.select_related("user", "room__hotel")
    ).order_by("-checked_in_at", "-pk")
    return render(
        request,
        "hotels/guests.jinja",
        {
            "page_obj": Paginator(guests, 10).get_page(request.GET.get("page")),
            "hotels": Hotel.objects.all(),
            "start": timezone.localtime(start),
            "end": timezone.localtime(end),
        },
    )
