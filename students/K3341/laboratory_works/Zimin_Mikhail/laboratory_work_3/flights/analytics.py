from django.db.models import Avg, Count, F, Q
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ACTIVE_RESERVATIONS, Airline, Airport, Flight, FlightStatus
from .queries import flight_occupancy, flights_with_occupancy
from .serializers import DateRangeSerializer


class OccupancyView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request, flight_id):
        flight = get_object_or_404(flights_with_occupancy(), pk=flight_id)
        return Response({"flight": flight.pk, "occupancy": flight_occupancy(flight)})


class AirlineFlightCountsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        period = DateRangeSerializer(data=request.query_params)
        period.is_valid(raise_exception=True)
        dates = period.validated_data
        rows = (
            Flight.objects.filter(departure_at__date__range=(dates["date_from"], dates["date_to"]))
            .values("airline_id", "airline__code", "airline__name", "status")
            .annotate(flight_count=Count("pk"))
            .order_by("airline__code", "status")
        )
        return Response([
            {
                "airline": row["airline_id"],
                "code": row["airline__code"],
                "name": row["airline__name"],
                "status": row["status"],
                "flight_count": row["flight_count"],
            }
            for row in rows
        ])


class PopularDestinationsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request, airport_code):
        airport = get_object_or_404(Airport, iata_code=airport_code)
        period = DateRangeSerializer(data=request.query_params)
        period.is_valid(raise_exception=True)
        dates = period.validated_data
        rows = (
            Flight.objects.filter(
                origin=airport,
                departure_at__date__range=(dates["date_from"], dates["date_to"]),
            )
            .exclude(status=FlightStatus.CANCELLED)
            .values("destination_id", "destination__iata_code", "destination__city")
            .annotate(
                reservation_count=Count(
                    "reservations",
                    filter=Q(reservations__status__in=ACTIVE_RESERVATIONS),
                )
            )
            .filter(reservation_count__gt=0)
            .order_by("-reservation_count", "destination__iata_code")
        )
        return Response([
            {
                "airport": row["destination_id"],
                "iata_code": row["destination__iata_code"],
                "city": row["destination__city"],
                "reservation_count": row["reservation_count"],
            }
            for row in rows
        ])


class AirlineRatingsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        airlines = Airline.objects.annotate(
            average_rating=Avg("flights__reviews__rating"),
            review_count=Count("flights__reviews"),
        ).order_by(F("average_rating").desc(nulls_last=True), "code")
        return Response([
            {
                "airline": airline.pk,
                "code": airline.code,
                "name": airline.name,
                "average_rating": None if airline.average_rating is None else round(airline.average_rating, 2),
                "review_count": airline.review_count,
            }
            for airline in airlines
        ])
