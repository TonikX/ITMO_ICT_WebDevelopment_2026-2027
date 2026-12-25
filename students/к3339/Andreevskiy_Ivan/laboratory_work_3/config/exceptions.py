from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from django.db.models.deletion import ProtectedError
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    if isinstance(exc, DjangoValidationError):
        exc = ValidationError(exc.message_dict if hasattr(exc, "message_dict") else exc.messages)
    if isinstance(exc, ProtectedError):
        return Response({"detail": "Запись используется в истории. Удаление запрещено."}, status=409)
    if isinstance(exc, IntegrityError):
        return Response({"detail": "Конфликт данных: проверьте уникальность и периоды записей."}, status=409)
    return exception_handler(exc, context)
