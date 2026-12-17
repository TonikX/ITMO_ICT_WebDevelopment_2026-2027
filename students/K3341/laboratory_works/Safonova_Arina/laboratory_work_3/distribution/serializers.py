from django.db.models import Sum
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import Delivery, Newspaper, NewspaperIssue, PostOffice, PrintingHouse, PrintRun


class NewspaperSerializer(serializers.ModelSerializer):
    class Meta:
        model = Newspaper
        fields = '__all__'
        read_only_fields = ['owner']


class PostOfficeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostOffice
        fields = '__all__'
        read_only_fields = ['owner']


class PrintingHouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrintingHouse
        fields = '__all__'
        read_only_fields = ['closed_at']


class NewspaperIssueSerializer(serializers.ModelSerializer):
    class Meta:
        model = NewspaperIssue
        fields = ['id', 'newspaper', 'issue_number', 'release_date', 'price']


class NewspaperDetailSerializer(NewspaperSerializer):
    issues = NewspaperIssueSerializer(many=True, read_only=True)


class IssueDetailSerializer(NewspaperIssueSerializer):
    printing_houses = serializers.SerializerMethodField()

    class Meta(NewspaperIssueSerializer.Meta):
        fields = NewspaperIssueSerializer.Meta.fields + ['printing_houses']

    def get_printing_houses(self, issue):
        houses = issue.printing_houses.distinct().order_by('id')
        return PrintingHouseSerializer(houses, many=True).data


class CloseSerializer(serializers.Serializer):
    replacement_printing_house = serializers.PrimaryKeyRelatedField(
        queryset=PrintingHouse.objects.select_for_update().filter(closed_at__isnull=True),
        required=False,
    )


class PrintRunSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrintRun
        fields = [
            'id',
            'issue',
            'printing_house',
            'circulation',
            'planned_print_date',
            'printed_at',
            'status',
        ]

    def validate(self, attrs):
        run = self.instance or PrintRun()
        status = attrs.get('status', run.status)
        printed_at = attrs.get('printed_at', run.printed_at)
        if (status == 'printed') != (printed_at is not None):
            raise ValidationError(
                'Время печати указывается только для напечатанного тиража и обязательно для него.'
            )
        if run.status == 'printed' and status != 'printed':
            raise ValidationError('Выполненную печать нельзя отменить.')

        house = attrs.get('printing_house') or run.printing_house
        if house.pk != run.printing_house_id:
            house = PrintingHouse.objects.select_for_update().get(pk=house.pk)
        if house.closed_at:
            if house.pk != run.printing_house_id or status != run.status:
                raise ValidationError('Печать в закрытой типографии запрещена.')
            if printed_at and printed_at >= house.closed_at:
                raise ValidationError('Тираж напечатан после закрытия типографии.')

        if run.pk:
            deliveries = run.deliveries.exclude(status='cancelled')
            if status == 'cancelled' and deliveries.exists():
                raise ValidationError('Сначала отмените поставки тиража.')
            total = deliveries.aggregate(total=Sum('quantity'))['total'] or 0
            if total > attrs.get('circulation', run.circulation):
                raise ValidationError('Объём поставок превышает тираж.')
            planned = attrs.get('planned_print_date', run.planned_print_date)
            if run.deliveries.filter(planned_delivery_date__lt=planned).exists():
                raise ValidationError('Печать запланирована позже поставки.')
            if printed_at and deliveries.filter(delivered_at__lt=printed_at).exists():
                raise ValidationError('Печать завершена позже поставки.')
        return attrs


class DeliverySerializer(serializers.ModelSerializer):
    class Meta:
        model = Delivery
        fields = '__all__'

    def validate(self, attrs):
        delivery = self.instance or Delivery()
        status = attrs.get('status', delivery.status)
        delivered_at = attrs.get('delivered_at', delivery.delivered_at)
        if (status == 'delivered') != (delivered_at is not None):
            raise ValidationError('Время поступления обязательно только для выполненной поставки.')
        if delivery.status == 'delivered' and status != 'delivered':
            raise ValidationError('Выполненную поставку нельзя отменить.')

        run = attrs.get('print_run') or delivery.print_run
        run = PrintRun.objects.select_for_update().get(pk=run.pk)
        planned = attrs.get('planned_delivery_date', delivery.planned_delivery_date)
        if planned < run.planned_print_date:
            raise ValidationError('Плановая поставка не может быть раньше плановой печати.')
        if status == 'cancelled':
            return attrs
        if run.status == 'cancelled':
            raise ValidationError('Тираж отменён.')
        if status == 'delivered' and (run.status != 'printed' or delivered_at < run.printed_at):
            raise ValidationError('Поставка возможна только после завершения печати.')

        others = run.deliveries.exclude(pk=delivery.pk).exclude(status='cancelled')
        total = others.aggregate(total=Sum('quantity'))['total'] or 0
        if total + attrs.get('quantity', delivery.quantity) > run.circulation:
            raise ValidationError('Объём поставок превышает тираж.')
        return attrs
