from django.db import transaction
from django.db.models.deletion import ProtectedError
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import SAFE_METHODS
from rest_framework.response import Response

from .models import Delivery, Newspaper, NewspaperIssue, PostOffice, PrintingHouse, PrintRun
from .serializers import (
    CloseSerializer,
    DeliverySerializer,
    IssueDetailSerializer,
    NewspaperDetailSerializer,
    NewspaperIssueSerializer,
    NewspaperSerializer,
    PostOfficeSerializer,
    PrintingHouseSerializer,
    PrintRunSerializer,
)


class BaseViewSet(viewsets.ModelViewSet):
    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.method not in SAFE_METHODS:
            return queryset.select_for_update()
        return queryset

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError('Запись используется и не может быть удалена.')


class OwnerViewSet(BaseViewSet):
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def check_object_permissions(self, request, obj):
        super().check_object_permissions(request, obj)
        if request.method not in SAFE_METHODS and obj.owner_id != request.user.id:
            raise PermissionDenied('Изменить или удалить запись может только её владелец.')


class NewspaperViewSet(OwnerViewSet):
    queryset = Newspaper.objects.order_by('id')

    def get_serializer_class(self):
        return NewspaperDetailSerializer if self.action == 'retrieve' else NewspaperSerializer

    @action(detail=True, methods=['get'])
    def certificate(self, request, pk=None):
        paper = self.get_object()
        return Response(
            {
                'title': paper.title,
                'publication_index': paper.publication_index,
                'price': str(paper.price),
            }
        )


class PostOfficeViewSet(OwnerViewSet):
    queryset = PostOffice.objects.order_by('id')
    serializer_class = PostOfficeSerializer


class NewspaperIssueViewSet(BaseViewSet):
    queryset = NewspaperIssue.objects.order_by('id')

    def get_serializer_class(self):
        return IssueDetailSerializer if self.action == 'retrieve' else NewspaperIssueSerializer


class PrintingHouseViewSet(BaseViewSet):
    queryset = PrintingHouse.objects.order_by('id')
    serializer_class = PrintingHouseSerializer

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def close(self, request, pk=None):
        house = self.get_object()
        if house.closed_at:
            raise ValidationError('Типография уже закрыта.')
        serializer = CloseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        replacement = serializer.validated_data.get('replacement_printing_house')
        if replacement == house:
            raise ValidationError('Выберите другую типографию.')

        plans = house.print_runs.select_for_update().filter(status='planned')
        if plans and not replacement:
            raise ValidationError('Укажите типографию для переноса тиражей.')
        now = timezone.now()
        if house.print_runs.filter(status='printed', printed_at__gte=now).exists():
            raise ValidationError('Время печати должно предшествовать закрытию.')

        for run in plans:
            new_run = PrintRun.objects.create(
                issue_id=run.issue_id,
                printing_house=replacement,
                circulation=run.circulation,
                planned_print_date=run.planned_print_date,
            )
            deliveries = run.deliveries.filter(status='planned')
            for delivery in deliveries:
                Delivery.objects.create(
                    print_run=new_run,
                    post_office_id=delivery.post_office_id,
                    quantity=delivery.quantity,
                    planned_delivery_date=delivery.planned_delivery_date,
                )
            deliveries.update(status='cancelled')
            run.status = 'cancelled'
            run.save(update_fields=['status'])

        house.closed_at = now
        house.save(update_fields=['closed_at'])
        return Response(self.get_serializer(house).data)


class PrintRunViewSet(BaseViewSet):
    queryset = PrintRun.objects.order_by('id')
    serializer_class = PrintRunSerializer

    def perform_destroy(self, instance):
        if instance.status == 'printed':
            raise ValidationError('Выполненный тираж нельзя удалить.')
        super().perform_destroy(instance)


class DeliveryViewSet(BaseViewSet):
    queryset = Delivery.objects.order_by('id')
    serializer_class = DeliverySerializer

    def perform_destroy(self, instance):
        if instance.status == 'delivered':
            raise ValidationError('Выполненную поставку нельзя удалить.')
        super().perform_destroy(instance)
