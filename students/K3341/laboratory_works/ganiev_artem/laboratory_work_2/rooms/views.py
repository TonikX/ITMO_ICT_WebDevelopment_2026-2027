from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from .forms import BookingForm, RoomFilter
from .models import Booking, Room
from .queries import catalog
from .workflow import SLOT_CONFLICT, save_request


def show(request, template, **context):
    return render(request, template, {"viewer": request.user, **context}, using="jinja2")


def register(request):
    if request.user.is_authenticated:
        return redirect("catalog")
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("catalog")
    return show(request, "form.jinja", title="Регистрация", submit_label="Создать аккаунт", form=form)


def room_list(request):
    filters = RoomFilter(request.GET)
    rooms = catalog(filters.cleaned_data) if filters.is_valid() else Room.objects.none()
    page = Paginator(rooms, 5).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    return show(request, "catalog.jinja", filters=filters, page=page, query=query.urlencode())


def room_detail(request, pk):
    room = get_object_or_404(catalog({}), pk=pk)
    return show(request, "room.jinja", room=room)


@login_required
def mine(request):
    bookings = request.user.bookings.select_related("room__building")
    return show(request, "bookings.jinja", title="Мои бронирования", bookings=bookings, staff=False)


@login_required
@require_http_methods(["GET", "POST"])
@transaction.atomic
def edit_booking(request, pk=None):
    booking = None
    if pk is not None:
        bookings = request.user.bookings
        if request.method == "POST":
            bookings = bookings.select_for_update()
        booking = get_object_or_404(bookings, pk=pk)
    form = BookingForm(
        request.POST if request.method == "POST" else None, instance=booking,
        initial={"room": request.GET.get("room")},
    )
    if request.method == "POST" and form.is_valid():
        entry = form.save(commit=False)
        entry.owner = request.user
        if save_request(entry):
            return redirect("mine")
        form.add_error("slot", SLOT_CONFLICT)
    title = "Изменение бронирования" if booking is not None else "Бронирование аудитории"
    return show(request, "form.jinja", title=title, submit_label="Сохранить заявку", form=form)


@login_required
@require_POST
def delete_booking(request, pk):
    get_object_or_404(request.user.bookings, pk=pk).delete()
    return redirect("mine")


@login_required
def moderation(request):
    if not request.user.is_staff:
        raise PermissionDenied
    bookings = Booking.objects.select_related("room__building", "owner")
    return show(request, "bookings.jinja", title="Очередь бронирований", bookings=bookings, staff=True)


@login_required
@require_POST
@transaction.atomic
def decide(request, pk):
    if not request.user.is_staff:
        raise PermissionDenied
    status = request.POST.get("status")
    if status not in (Booking.Status.APPROVED, Booking.Status.REJECTED):
        return HttpResponseBadRequest("Неизвестное решение.")
    booking = get_object_or_404(Booking.objects.select_for_update(), pk=pk)
    if booking.status != Booking.Status.PENDING:
        return HttpResponseBadRequest("Заявка уже рассмотрена.")
    booking.status = status
    booking.save(update_fields=["status"])
    return redirect("moderation")
