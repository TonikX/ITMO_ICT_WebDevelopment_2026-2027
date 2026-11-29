from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Avg, Count, Exists, Min, OuterRef, Prefetch, Q
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import ReservationForm, ReviewForm
from .models import Amenity, Hotel, Reservation, Review, RoomType


class HotelListView(ListView):
    model = Hotel
    template_name = "hotels/hotel_list.jinja2"
    context_object_name = "hotels"
    paginate_by = 6

    def get_queryset(self):
        queryset = (
            Hotel.objects
            .select_related("owner")
            .annotate(
                min_price=Min("room_types__price_per_night"),
                average_rating=Avg("rooms__reviews__rating"),
            )
        )
        query = self.request.GET.get("q", "").strip()
        capacity = self.request.GET.get("capacity", "").strip()
        min_price = self.request.GET.get("min_price", "").strip()
        max_price = self.request.GET.get("max_price", "").strip()
        amenity = self.request.GET.get("amenity", "").strip()
        ordering = self.request.GET.get("ordering", "name")

        if query:
            queryset = queryset.filter(
                Q(name__icontains=query)
                | Q(address__icontains=query)
                | Q(description__icontains=query)
            )
        if capacity.isdigit():
            queryset = queryset.filter(room_types__capacity__gte=capacity)
        if min_price:
            queryset = queryset.filter(
                room_types__price_per_night__gte=min_price,
            )
        if max_price:
            queryset = queryset.filter(
                room_types__price_per_night__lte=max_price,
            )
        if amenity.isdigit():
            queryset = queryset.filter(room_types__amenities__pk=amenity)

        ordering_fields = {
            "name": "name",
            "price_asc": "min_price",
            "price_desc": "-min_price",
            "rating": "-average_rating",
        }
        return queryset.order_by(ordering_fields.get(ordering, "name")).distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query_params = self.request.GET.copy()
        query_params.pop("page", None)
        context["query_string"] = query_params.urlencode()
        context["amenities"] = Amenity.objects.all()
        context["filters"] = self.request.GET

        page_obj = context.get("page_obj")
        if page_obj:
            context["page_range"] = page_obj.paginator.get_elided_page_range(
                page_obj.number,
                on_each_side=2,
                on_ends=1,
            )
            context["ellipsis"] = page_obj.paginator.ELLIPSIS
        return context


class HotelDetailView(DetailView):
    model = Hotel
    template_name = "hotels/hotel_detail.jinja2"
    context_object_name = "hotel"

    def get_queryset(self):
        room_types = (
            RoomType.objects
            .prefetch_related("amenities")
            .annotate(
                active_room_count=Count(
                    "rooms",
                    filter=Q(rooms__is_active=True),
                    distinct=True,
                ),
            )
        )
        return (
            Hotel.objects
            .select_related("owner")
            .prefetch_related(Prefetch("room_types", queryset=room_types))
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["reviews"] = (
            Review.objects
            .filter(room__hotel=self.object)
            .select_related("author", "room", "room__room_type")
        )
        context["average_rating"] = context["reviews"].aggregate(
            value=Avg("rating"),
        )["value"]
        return context


def find_available_room(room_type, check_in, check_out, exclude_pk=None):
    occupied = Reservation.objects.filter(
        room__room_type=room_type,
        status__in=(
            Reservation.Status.PENDING,
            Reservation.Status.CONFIRMED,
            Reservation.Status.CHECKED_IN,
        ),
        check_in_date__lt=check_out,
        check_out_date__gt=check_in,
    )
    if exclude_pk:
        occupied = occupied.exclude(pk=exclude_pk)

    return (
        room_type.rooms
        .filter(is_active=True)
        .exclude(pk__in=occupied.values("room_id"))
        .first()
    )


class ReservationCreateView(LoginRequiredMixin, CreateView):
    model = Reservation
    form_class = ReservationForm
    template_name = "hotels/reservation_form.jinja2"
    success_url = reverse_lazy("hotels:reservation_list")

    def get_room_type(self):
        if not hasattr(self, "_room_type"):
            self._room_type = get_object_or_404(
                RoomType.objects.select_related("hotel"),
                pk=self.kwargs["room_type_pk"],
            )
        return self._room_type

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["room_type"] = self.get_room_type()
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["room_type"] = self.get_room_type()
        return context

    def form_valid(self, form):
        room = find_available_room(
            self.get_room_type(),
            form.cleaned_data["check_in_date"],
            form.cleaned_data["check_out_date"],
        )
        if room is None:
            form.add_error(
                None,
                "На выбранные даты свободных номеров этого типа нет.",
            )
            return self.form_invalid(form)

        form.instance.guest = self.request.user
        form.instance.room = room
        messages.success(self.request, "Номер успешно забронирован.")
        return super().form_valid(form)


class ReservationListView(LoginRequiredMixin, ListView):
    model = Reservation
    template_name = "hotels/reservation_list.jinja2"
    context_object_name = "reservations"

    def get_queryset(self):
        return (
            Reservation.objects
            .filter(guest=self.request.user)
            .select_related("room", "room__hotel", "room__room_type")
            .annotate(
                has_review=Exists(
                    Review.objects.filter(reservation=OuterRef("pk")),
                ),
            )
        )


class ReservationOwnerMixin(LoginRequiredMixin):
    def get_queryset(self):
        return (
            Reservation.objects
            .filter(
                guest=self.request.user,
                status__in=(
                    Reservation.Status.PENDING,
                    Reservation.Status.CONFIRMED,
                ),
            )
            .select_related("room", "room__hotel", "room__room_type")
        )


class ReservationUpdateView(ReservationOwnerMixin, UpdateView):
    model = Reservation
    form_class = ReservationForm
    template_name = "hotels/reservation_form.jinja2"
    success_url = reverse_lazy("hotels:reservation_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["room_type"] = self.object.room.room_type
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["room_type"] = self.object.room.room_type
        return context

    def form_valid(self, form):
        room = find_available_room(
            self.object.room.room_type,
            form.cleaned_data["check_in_date"],
            form.cleaned_data["check_out_date"],
            exclude_pk=self.object.pk,
        )
        if room is None:
            form.add_error(
                None,
                "На выбранные даты свободных номеров этого типа нет.",
            )
            return self.form_invalid(form)

        form.instance.guest = self.request.user
        form.instance.room = room
        messages.success(self.request, "Бронирование обновлено.")
        return super().form_valid(form)


class ReservationDeleteView(ReservationOwnerMixin, DeleteView):
    model = Reservation
    template_name = "hotels/reservation_confirm_delete.jinja2"
    context_object_name = "reservation"
    success_url = reverse_lazy("hotels:reservation_list")

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Бронирование удалено.")
        return super().delete(request, *args, **kwargs)


class ReviewCreateView(LoginRequiredMixin, CreateView):
    model = Review
    form_class = ReviewForm
    template_name = "hotels/review_form.jinja2"
    success_url = reverse_lazy("hotels:reservation_list")

    def get_reservation(self):
        if not hasattr(self, "_reservation"):
            self._reservation = get_object_or_404(
                Reservation.objects.select_related(
                    "room",
                    "room__hotel",
                    "room__room_type",
                ),
                pk=self.kwargs["reservation_pk"],
                guest=self.request.user,
                status=Reservation.Status.COMPLETED,
                review__isnull=True,
            )
        return self._reservation

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["reservation"] = self.get_reservation()
        return context

    def form_valid(self, form):
        reservation = self.get_reservation()
        form.instance.reservation = reservation
        form.instance.author = self.request.user
        form.instance.room = reservation.room
        form.instance.stay_start = reservation.check_in_date
        form.instance.stay_end = reservation.check_out_date
        messages.success(self.request, "Спасибо! Отзыв опубликован.")
        return super().form_valid(form)


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser


class GuestReportView(StaffRequiredMixin, ListView):
    model = Reservation
    template_name = "hotels/guest_report.jinja2"
    context_object_name = "stays"
    paginate_by = 20

    def get_queryset(self):
        month_ago = timezone.localdate() - timedelta(days=30)
        queryset = (
            Reservation.objects
            .filter(
                check_out_date__gte=month_ago,
                status__in=(
                    Reservation.Status.CHECKED_IN,
                    Reservation.Status.COMPLETED,
                ),
            )
            .select_related("guest", "room", "room__hotel", "room__room_type")
        )
        hotel = self.request.GET.get("hotel", "")
        if hotel.isdigit():
            queryset = queryset.filter(room__hotel_id=hotel)
        return queryset.order_by("-check_in_date")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["hotels"] = Hotel.objects.all()
        context["selected_hotel"] = self.request.GET.get("hotel", "")
        context["period_start"] = timezone.localdate() - timedelta(days=30)
        query_params = self.request.GET.copy()
        query_params.pop("page", None)
        context["query_string"] = query_params.urlencode()
        return context
