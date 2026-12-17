"""OpenAPI shapes for nested actions, reports and Djoser accounts."""

from djoser.views import TokenDestroyView, UserViewSet
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    extend_schema,
    extend_schema_view,
    inline_serializer,
)
from rest_framework import serializers as s

from bookings.reports import BookingReportViewSet
from bookings.serializers import BookingSerializer
from bookings.views import BookingViewSet
from club.serializers import BilliardTypeTablesSerializer, TableClientsSerializer
from club.views import BilliardTypeViewSet, TableViewSet


@extend_schema_view(set_password=extend_schema(responses={204: None}))
class ClubUserViewSet(UserViewSet):
    """Djoser account operations exposed by this project."""


interval = inline_serializer(
    "TimeInterval", {"starts_at": s.DateTimeField(), "ends_at": s.DateTimeField()}
)
availability = inline_serializer(
    "Availability",
    {
        "table": s.IntegerField(),
        "date": s.DateField(),
        "timezone": s.CharField(),
        "slot_minutes": s.IntegerField(),
        "max_duration_minutes": s.IntegerField(),
        "busy": interval.__class__(many=True),
        "free_slots": interval.__class__(many=True),
    },
)
extend_schema_view(
    list=extend_schema(parameters=[OpenApiParameter("billiard_type", int)]),
    clients=extend_schema(
        responses=TableClientsSerializer,
        description="Только администратор. Уникальные клиенты, включая историю отмен.",
    ),
    availability=extend_schema(
        parameters=[
            OpenApiParameter(
                "date",
                OpenApiTypes.DATE,
                required=True,
                examples=[OpenApiExample("Дата", value="2027-01-20")],
            )
        ],
        responses=availability,
    ),
)(TableViewSet)
extend_schema_view(tables=extend_schema(responses=BilliardTypeTablesSerializer))(
    BilliardTypeViewSet
)
extend_schema_view(
    create=extend_schema(
        examples=[
            OpenApiExample(
                "Бронирование",
                value={
                    "table": 1,
                    "starts_at": "2027-01-20T12:00:00+03:00",
                    "ends_at": "2027-01-20T13:00:00+03:00",
                },
                request_only=True,
            )
        ],
        description="Будущее время с часовым поясом, шаг 30 минут, длительность 30–240 минут. Владелец, тариф и цена назначаются сервером. Ошибки ввода: 400.",
    ),
    cancel=extend_schema(request=None, responses=BookingSerializer),
)(BookingViewSet)


def report_response(name, **extra):
    return inline_serializer(
        name,
        {
            "booking_count": s.IntegerField(),
            "booking_value": s.CharField(),
            "booked_minutes": s.IntegerField(),
            **extra,
        },
    )


period = [
    OpenApiParameter(
        name,
        OpenApiTypes.DATE,
        required=True,
        description="Включительно, по дате начала брони в Europe/Moscow.",
        examples=[OpenApiExample(name, value="2027-01-20")],
    )
    for name in ("date_from", "date_to")
]
for action, response, many in [
    (
        "summary",
        report_response("Summary", client_count=s.IntegerField(), cancelled_count=s.IntegerField()),
        False,
    ),
    (
        "tables",
        report_response("TableReport", table_id=s.IntegerField(), table__number=s.IntegerField()),
        True,
    ),
    ("days", report_response("DayReport", day=s.DateField()), True),
    (
        "clients",
        report_response("ClientReport", user__username=s.CharField(), user_id=s.IntegerField()),
        True,
    ),
]:
    extend_schema_view(
        **{
            action: extend_schema(
                parameters=period,
                responses=response.__class__(many=many),
                description="Только администратор. Стоимость подтверждённых бронирований, а не оплаченная выручка. summary дополнительно считает отмены. Ошибки периода: 400.",
            )
        }
    )(BookingReportViewSet)


@extend_schema_view(post=extend_schema(request=None, responses={204: None}))
class LogoutView(TokenDestroyView):
    """Token revocation has no request payload or response body."""


def describe_contract(result, generator, request, public):
    """Correct public reads and Djoser's token response without changing API behavior."""
    for path, operations in result["paths"].items():
        if path.startswith(
            ("/api/tables/", "/api/tariffs/", "/api/billiard-types/", "/api/opening-hours/")
        ) and not path.endswith("/clients/"):
            if "get" in operations:
                operations["get"].setdefault("security", []).append({})
    login = result["paths"]["/auth/token/login/"]["post"]
    login["responses"]["200"] = {
        "description": "Токен Djoser",
        "content": {
            "application/json": {
                "schema": {
                    "type": "object",
                    "required": ["auth_token"],
                    "properties": {"auth_token": {"type": "string"}},
                }
            }
        },
    }
    patch = result["paths"]["/api/tariffs/{id}/"]["patch"]
    patch["requestBody"] = {
        "content": {
            "application/json": {
                "schema": {
                    "type": "object",
                    "properties": {"is_active": {"type": "boolean"}},
                },
                "example": {"is_active": False},
            }
        }
    }
    return result
