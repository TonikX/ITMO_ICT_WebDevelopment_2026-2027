from django.db.models import F, Sum
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Delivery, Newspaper, PostOffice, PrintingHouse, PrintRun


class QuerySerializer(serializers.Serializer):
    newspaper = serializers.IntegerField(min_value=1, required=False)
    printing_house = serializers.IntegerField(min_value=1, required=False)
    address = serializers.CharField(required=False)
    price = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0, required=False)
    quantity = serializers.IntegerField(min_value=1, required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)


def parameters(request, *required):
    serializer = QuerySerializer(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data
    for field in required:
        if field not in data:
            raise serializers.ValidationError({field: 'Обязательный параметр.'})
    return data


@api_view(['GET'])
def printing_addresses(request):
    data = parameters(request, 'newspaper')
    paper = get_object_or_404(Newspaper, pk=data['newspaper'])
    rows = (
        PrintingHouse.objects.filter(
            print_runs__issue__newspaper=paper,
            print_runs__status='printed',
        )
        .values('address')
        .distinct()
        .order_by('address')
    )
    return Response(list(rows))


@api_view(['GET'])
def largest_editor(request):
    data = parameters(request, 'printing_house')
    house = get_object_or_404(PrintingHouse, pk=data['printing_house'])
    papers = (
        Newspaper.objects.filter(
            issues__print_runs__printing_house=house,
            issues__print_runs__status='printed',
        )
        .values('id', 'title', 'editor_last_name')
        .annotate(
            circulation=Sum('issues__print_runs__circulation'),
        )
        .order_by('-circulation', 'id')
    )
    if not papers:
        return Response([])
    maximum = papers[0]['circulation']
    return Response([paper for paper in papers if paper['circulation'] == maximum])


@api_view(['GET'])
def expensive_destinations(request):
    data = parameters(request, 'price')
    offices = (
        PostOffice.objects.filter(
            deliveries__status='delivered',
            deliveries__print_run__issue__price__gt=data['price'],
        )
        .values('id', 'number', 'address')
        .distinct()
        .order_by('id')
    )
    return Response(list(offices))


def shipments(deliveries):
    return (
        deliveries.values(
            'post_office_id',
            number=F('post_office__number'),
            newspaper_id=F('print_run__issue__newspaper_id'),
            title=F('print_run__issue__newspaper__title'),
        )
        .annotate(quantity=Sum('quantity'))
        .order_by('post_office_id', 'newspaper_id')
    )


@api_view(['GET'])
def small_deliveries(request):
    data = parameters(request, 'quantity')
    rows = shipments(Delivery.objects.filter(status='delivered')).filter(quantity__lt=data['quantity'])
    return Response(list(rows))


@api_view(['GET'])
def newspaper_destinations(request):
    data = parameters(request, 'newspaper', 'address')
    paper = get_object_or_404(Newspaper, pk=data['newspaper'])
    offices = (
        PostOffice.objects.filter(
            deliveries__status='delivered',
            deliveries__print_run__issue__newspaper=paper,
            deliveries__print_run__printing_house__address=data['address'],
        )
        .values('id', 'number', 'address')
        .distinct()
        .order_by('id')
    )
    return Response(list(offices))


@api_view(['GET'])
def report(request):
    data = parameters(request)
    start, end = data.get('date_from'), data.get('date_to')
    if start and end and start > end:
        raise serializers.ValidationError('Дата начала позже даты окончания.')

    runs = PrintRun.objects.filter(status='printed')
    deliveries = Delivery.objects.filter(status='delivered')
    if start:
        runs = runs.filter(printed_at__date__gte=start)
        deliveries = deliveries.filter(delivered_at__date__gte=start)
    if end:
        runs = runs.filter(printed_at__date__lte=end)
        deliveries = deliveries.filter(delivered_at__date__lte=end)

    result = []
    for house in PrintingHouse.objects.order_by('id'):
        papers = (
            runs.filter(printing_house=house)
            .values(
                newspaper_id=F('issue__newspaper_id'),
                title=F('issue__newspaper__title'),
            )
            .annotate(quantity=Sum('circulation'))
            .order_by('newspaper_id')
        )
        received = shipments(deliveries.filter(print_run__printing_house=house))
        result.append(
            {
                'printing_house': house.pk,
                'name': house.name,
                'total_circulation': sum(paper['quantity'] for paper in papers),
                'newspaper_count': len(papers),
                'newspapers': list(papers),
                'deliveries': list(received),
            }
        )
    return Response(result)
