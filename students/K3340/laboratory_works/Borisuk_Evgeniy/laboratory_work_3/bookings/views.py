"""Private booking history with a dedicated cancellation action."""

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from bookings.models import Booking
from bookings.serializers import BookingSerializer
from bookings.services import cancel_booking


class BookingViewSet(viewsets.ModelViewSet):
    http_method_names = ["get", "post", "head", "options"]
    serializer_class = BookingSerializer

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Booking.objects.none()
        queryset = Booking.objects.select_related("table", "tariff", "user")
        return queryset if self.request.user.is_staff else queryset.filter(user=self.request.user)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        """Filter ownership before invoking the locked cancellation service."""
        booking = self.get_object()
        result = cancel_booking(actor=request.user, booking_id=booking.pk)
        return Response(self.get_serializer(result).data)
