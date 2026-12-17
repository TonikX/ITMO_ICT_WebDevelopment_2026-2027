"""Shared REST validation, permissions and domain error translation."""

from django.core.exceptions import ObjectDoesNotExist
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.permissions import SAFE_METHODS, BasePermission
from rest_framework.response import Response
from rest_framework.views import exception_handler

from club.exceptions import ConflictError


class StrictInputMixin:
    """Reject unknown and read-only input instead of silently ignoring it."""

    def to_internal_value(self, data):
        if hasattr(data, "keys"):
            allowed = {name for name, field in self.fields.items() if not field.read_only}
            invalid = set(data.keys()) - allowed
            if invalid:
                raise serializers.ValidationError(
                    {name: ["Поле нельзя передавать в этом запросе."] for name in sorted(invalid)}
                )
        return super().to_internal_value(data)


class PublicReadAdminWrite(BasePermission):
    """Allow public catalog reading and active administrator writes."""

    def has_permission(self, request, view) -> bool:
        return request.method in SAFE_METHODS or bool(
            request.user.is_authenticated and request.user.is_active and request.user.is_staff
        )


def domain_exception_handler(exc, context):
    """Preserve DRF errors and translate expected service exceptions."""
    if isinstance(exc, ConflictError):
        return Response({"detail": str(exc)}, status=409)
    if isinstance(exc, DjangoValidationError):
        data = (
            exc.message_dict if hasattr(exc, "message_dict") else {"non_field_errors": exc.messages}
        )
        return Response(data, status=400)
    if isinstance(exc, ObjectDoesNotExist):
        return Response({"detail": "Объект не найден."}, status=404)
    return exception_handler(exc, context)
