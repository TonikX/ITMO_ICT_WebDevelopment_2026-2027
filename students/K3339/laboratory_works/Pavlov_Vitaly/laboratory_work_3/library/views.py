from datetime import timedelta

from django.db import transaction
from django.db.models import Count, ProtectedError
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet

from .models import Author, Book, Copy, Hall, Issue, Reader, Registration
from .serializers import (
    AuthorSerializer, BookDetailSerializer, BookSerializer, CopyDetailSerializer, CopySerializer,
    HallSerializer, IssueDetailSerializer, IssueSerializer, ReaderDetailSerializer, ReaderSerializer,
    RegisterSerializer, RegistrationSerializer,
)


# общий CRUD: вложенный сериализатор для просмотра одного объекта и понятная ошибка при удалении
class LibraryViewSet(ModelViewSet):
    detail_serializer_class = None

    def get_serializer_class(self):
        if self.action == "retrieve" and self.detail_serializer_class is not None:
            return self.detail_serializer_class
        return self.serializer_class

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": "Нельзя удалить: на объект ссылаются другие записи."},
                status=status.HTTP_409_CONFLICT,
            )


class AuthorViewSet(LibraryViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer


class HallViewSet(LibraryViewSet):
    queryset = Hall.objects.all()
    serializer_class = HallSerializer


class BookViewSet(LibraryViewSet):
    queryset = Book.objects.prefetch_related("authors")
    serializer_class = BookSerializer
    detail_serializer_class = BookDetailSerializer

    # сколько экземпляров книги есть в каждом зале
    @action(detail=True)
    def halls(self, request, pk=None):
        book = self.get_object()
        halls = (
            Hall.objects
            .filter(copies__book=book, copies__written_off_date=None)
            .annotate(copies_count=Count("copies"))
        )

        result = []
        for hall in halls:
            result.append({"hall": hall.name, "copies": hall.copies_count})
        return Response(result)


class CopyViewSet(LibraryViewSet):
    queryset = Copy.objects.all()
    serializer_class = CopySerializer
    detail_serializer_class = CopyDetailSerializer

    @action(detail=True, methods=["post"])
    def write_off(self, request, pk=None):
        copy = self.get_object()
        if copy.written_off_date is not None:
            raise ValidationError({"detail": "Экземпляр уже списан."})
        if copy.issues.filter(return_date=None).exists():
            raise ValidationError({"detail": "Экземпляр на руках, сначала закройте выдачу."})

        copy.written_off_date = timezone.localdate()
        copy.save()
        return Response(CopySerializer(copy).data)


class ReaderViewSet(LibraryViewSet):
    queryset = Reader.objects.all()
    serializer_class = ReaderSerializer
    detail_serializer_class = ReaderDetailSerializer

    # запись в зал, переход в другой зал и перерегистрация: старая запись закрывается, создаётся новая
    @action(detail=True, methods=["post"], serializer_class=RegisterSerializer)
    def register(self, request, pk=None):
        reader = self.get_object()
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        hall = serializer.validated_data["hall"]
        card_number = serializer.validated_data["card_number"]

        same_card = Registration.objects.filter(card_number=card_number, date_end=None)
        if same_card.exclude(reader=reader).exists():
            raise ValidationError({"card_number": ["Билет с таким номером уже выдан другому читателю."]})

        with transaction.atomic():
            reader.registrations.filter(date_end=None).update(date_end=timezone.localdate())
            registration = Registration.objects.create(reader=reader, hall=hall, card_number=card_number)

        return Response(RegistrationSerializer(registration).data, status=status.HTTP_201_CREATED)

    # читатель выбывает из библиотеки
    @action(detail=True, methods=["post"])
    def leave(self, request, pk=None):
        reader = self.get_object()
        registration = reader.registrations.filter(date_end=None).first()
        if registration is None:
            raise ValidationError({"detail": "Читатель не записан в библиотеку."})
        if reader.issues.filter(return_date=None).exists():
            raise ValidationError({"detail": "Читатель не вернул книги."})

        registration.date_end = timezone.localdate()
        registration.save()
        return Response(RegistrationSerializer(registration).data)

    # исключить всех, кто записался больше года назад и не прошёл перерегистрацию
    @action(detail=False, methods=["post"])
    def exclude_expired(self, request):
        today = timezone.localdate()
        year_ago = today - timedelta(days=365)
        count = Registration.objects.filter(date_end=None, date_start__lt=year_ago).update(date_end=today)
        return Response({"excluded": count})


# история записей только для чтения, меняется через операции читателя
class RegistrationViewSet(ReadOnlyModelViewSet):
    queryset = Registration.objects.all()
    serializer_class = RegistrationSerializer


class IssueViewSet(LibraryViewSet):
    queryset = Issue.objects.all()
    serializer_class = IssueSerializer
    detail_serializer_class = IssueDetailSerializer
    # выдачу нельзя переписать, можно только вернуть книгу
    http_method_names = ["get", "post", "delete", "head", "options"]

    @action(detail=True, methods=["post"])
    def return_book(self, request, pk=None):
        issue = self.get_object()
        if issue.return_date is not None:
            raise ValidationError({"detail": "Книга уже возвращена."})

        issue.return_date = timezone.localdate()
        issue.save()
        return Response(IssueSerializer(issue).data)
