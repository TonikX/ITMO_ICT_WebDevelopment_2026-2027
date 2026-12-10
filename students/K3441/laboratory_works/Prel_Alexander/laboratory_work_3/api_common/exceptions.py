from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models.deletion import ProtectedError
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    if isinstance(exc, DjangoValidationError):
        exc = ValidationError(
            exc.message_dict if hasattr(exc, "message_dict") else {"non_field_errors": exc.messages}
        )
    if isinstance(exc, ProtectedError):
        return Response(
            {"detail": "Объект используется связанными записями. Сначала обработайте связи."},
            status=409,
        )
    return exception_handler(exc, context)
