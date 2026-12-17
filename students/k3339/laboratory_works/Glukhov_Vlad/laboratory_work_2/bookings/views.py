from datetime import timedelta

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .forms import ReservationForm, ReviewForm, SignupForm
from .models import Reservation, Review, Room


def page(request, template, **context):
    return render(request, f"{template}.html", context, using="jinja2")


def rooms(request):
    query = request.GET.get("q", "").strip()
    kind = request.GET.get("kind", "")
    rooms = Room.objects.select_related("hotel").order_by("hotel__name", "number", "pk")
    if query:
        rooms = rooms.filter(Q(hotel__name__icontains=query) | Q(hotel__address__icontains=query) | Q(amenities__icontains=query))
    if kind in Room.Type.values:
        rooms = rooms.filter(kind=kind)
    result = Paginator(rooms, 6).get_page(request.GET.get("page"))
    return page(request, "rooms", result=result, query=query, kind=kind, kinds=Room.Type.choices)


def room_detail(request, pk):
    room = get_object_or_404(Room.objects.select_related("hotel"), pk=pk)
    reviews = Review.objects.filter(reservation__room=room).select_related("reservation__guest").order_by("-created_at")
    return page(request, "room", room=room, reviews=reviews)


def signup(request):
    form = SignupForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("rooms")
    return page(request, "form", title="Регистрация", form=form, submit="Создать аккаунт")


@login_required
def reservations(request):
    bookings = Reservation.objects.filter(guest=request.user).select_related("room__hotel", "review")
    return page(request, "reservations", bookings=bookings, status=Reservation.Status)


@login_required
@require_http_methods(["GET", "POST"])
@transaction.atomic
def reservation_form(request, room_id=None, pk=None):
    if pk is None:
        room = get_object_or_404(Room, pk=room_id)
        reservation = Reservation(room=room, guest=request.user)
    else:
        reservation = get_object_or_404(Reservation, pk=pk, guest=request.user, status=Reservation.Status.BOOKED)
        room = reservation.room
    if request.method == "POST":
        Room.objects.select_for_update().get(pk=room.pk)
        if pk is not None:
            reservation = get_object_or_404(
                Reservation.objects.select_for_update(), pk=pk, guest=request.user, status=Reservation.Status.BOOKED,
            )
    form = ReservationForm(request.POST if request.method == "POST" else None, instance=reservation)
    if request.method == "POST" and form.is_valid() and form.check_availability():
        form.save()
        return redirect("reservations")
    return page(request, "form", title=f"Бронирование · {room}", form=form, submit="Сохранить")


@login_required
@require_http_methods(["GET", "POST"])
@transaction.atomic
def cancel(request, pk):
    entries = Reservation.objects.filter(guest=request.user, status=Reservation.Status.BOOKED)
    if request.method == "POST":
        get_object_or_404(entries.select_for_update(), pk=pk).delete()
        return redirect("reservations")
    return page(request, "cancel", reservation=get_object_or_404(entries, pk=pk))


@login_required
@require_http_methods(["GET", "POST"])
@transaction.atomic
def review(request, pk):
    reservation = get_object_or_404(
        Reservation.objects.select_for_update(), pk=pk, guest=request.user, status=Reservation.Status.CHECKED_OUT,
    )
    if Review.objects.filter(reservation=reservation).exists():
        return redirect("reservations")
    form = ReviewForm(request.POST if request.method == "POST" else None, instance=Review(reservation=reservation))
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("reservations")
    return page(request, "form", title="Отзыв о номере", form=form, submit="Опубликовать")


@staff_member_required(login_url="login")
def guests(request):
    now = timezone.now()
    records = Reservation.objects.filter(
        checked_in_at__lte=now,
    ).filter(Q(checked_out_at__isnull=True) | Q(checked_out_at__gte=now - timedelta(days=30)))
    result = records.select_related("guest", "room__hotel").order_by("-checked_in_at")
    return page(request, "guests", records=result)
