from django.db import IntegrityError
from django.db.models.deletion import ProtectedError
from rest_framework.response import Response
from rest_framework.views import exception_handler


def handle_api_error(exc, context):
    if isinstance(exc, ProtectedError):
        return Response({"detail": "На запись ссылаются другие записи."}, status=409)
    if isinstance(exc, IntegrityError):
        return Response({"detail": "Запись конфликтует с существующими данными."}, status=409)
    return exception_handler(exc, context)
