from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from decimal import Decimal, InvalidOperation
from django.db.models import F, Sum
from django.db import transaction
from django.shortcuts import get_object_or_404

from .models import Delivery, Newspaper, PostOffice, Printing, PrintShop, Release
from .serializers import (
    DeliverySerializer,
    NewspaperSerializer,
    PostOfficeSerializer,
    PrintingSerializer,
    PrintShopSerializer,
    ReleaseSerializer,
)


class NewspaperViewSet(viewsets.ModelViewSet):
    queryset = Newspaper.objects.all()
    serializer_class = NewspaperSerializer

    @action(detail=False, methods=["get"], url_path="printing-addresses")
    def printing_addresses(self, request):
        title = request.query_params.get("title")
        if not title:
            return Response({"detail": "Укажите title."}, status=400)

        addresses = (
            PrintShop.objects
            .filter(printings__release__newspaper__title=title)
            .values_list("address", flat=True)
            .distinct()
        )
        return Response({"title": title, "addresses": list(addresses)})

    @action(detail=False, methods=["get"], url_path="offices-above-price")
    def offices_above_price(self, request):
        try:
            price = Decimal(request.query_params.get("price"))
            if not price.is_finite():
                raise InvalidOperation
        except (TypeError, InvalidOperation):
            return Response({"detail": "Укажите корректную цену price."}, status=400)

        offices = (
            PostOffice.objects
            .filter(deliveries__printing__release__newspaper__price__gt=price)
            .values("number", "address")
            .distinct()
        )
        return Response({"post_offices": list(offices)})

    @action(detail=True, methods=["get"])
    def destinations(self, request, pk=None):
        address = request.query_params.get("address")
        if not address:
            return Response({"detail": "Укажите адрес типографии address."}, status=400)

        newspaper = self.get_object()
        offices = (
            PostOffice.objects
            .filter(
                deliveries__printing__release__newspaper=newspaper,
                deliveries__printing__print_shop__address=address,
            )
            .values("number", "address")
            .distinct()
        )
        return Response({"newspaper": newspaper.title, "post_offices": list(offices)})

    @action(detail=True, methods=["get"])
    def certificate(self, request, pk=None):
        newspaper = self.get_object()
        return Response({
            "title": newspaper.title,
            "publication_index": newspaper.publication_index,
            "price": str(newspaper.price),
        })


class ReleaseViewSet(viewsets.ModelViewSet):
    queryset = Release.objects.all()
    serializer_class = ReleaseSerializer


class PrintShopViewSet(viewsets.ModelViewSet):
    queryset = PrintShop.objects.all()
    serializer_class = PrintShopSerializer

    @action(detail=True, methods=["get"], url_path="top-editor")
    def top_editor(self, request, pk=None):
        shop = self.get_object()
        newspaper = (
            Printing.objects
            .filter(print_shop=shop)
            .values(
                newspaper_id=F("release__newspaper_id"),
                title=F("release__newspaper__title"),
                editor_last_name=F("release__newspaper__editor_last_name"),
            )
            .annotate(total_copies=Sum("copies"))
            .order_by("-total_copies", "newspaper_id")
            .first()
        )
        if newspaper is None:
            return Response({"detail": "В этой типографии нет тиражей."}, status=404)

        return Response({"print_shop": shop.name, **newspaper})

    @action(detail=False, methods=["get"])
    def report(self, request):
        result = []

        for shop in PrintShop.objects.all().order_by("id"):
            by_newspaper = list(
                Printing.objects
                .filter(print_shop=shop)
                .values(
                    newspaper_id=F("release__newspaper_id"),
                    title=F("release__newspaper__title"),
                )
                .annotate(total_copies=Sum("copies"))
                .order_by("title")
            )

            shipments = list(
                Delivery.objects
                .filter(printing__print_shop=shop)
                .values(
                    office_number=F("post_office__number"),
                    office_address=F("post_office__address"),
                    newspaper=F("printing__release__newspaper__title"),
                )
                .annotate(total_copies=Sum("copies"))
                .order_by("office_number", "newspaper")
            )

            result.append({
                "print_shop": shop.name,
                "address": shop.address,
                "is_active": shop.is_active,
                "newspaper_titles_count": len(by_newspaper),
                "total_copies": sum(row["total_copies"] for row in by_newspaper),
                "by_newspaper": by_newspaper,
                "shipments": shipments,
            })

        return Response(result)

    @action(detail=True, methods=["post"])
    def close(self, request, pk=None):
        try:
            replacement_id = int(request.data.get("replacement_shop_id"))
        except (TypeError, ValueError):
            return Response({"detail": "Укажите replacement_shop_id."}, status=400)

        with transaction.atomic():
            shop = self.get_object()

            if not shop.is_active:
                return Response({"detail": "Типография уже закрыта."}, status=400)
            if shop.pk == replacement_id:
                return Response({"detail": "Нужна другая типография."}, status=400)

            replacement = get_object_or_404(
                PrintShop, pk=replacement_id, is_active=True
            )

            moved = 0
            for old_printing in Printing.objects.filter(print_shop=shop):
                new_printing, created = Printing.objects.get_or_create(
                    release=old_printing.release,
                    print_shop=replacement,
                    defaults={"copies": old_printing.copies},
                )
                if not created:
                    new_printing.copies += old_printing.copies
                    new_printing.save(update_fields=["copies"])

                for old_delivery in Delivery.objects.filter(printing=old_printing):
                    new_delivery, created = Delivery.objects.get_or_create(
                        printing=new_printing,
                        post_office=old_delivery.post_office,
                        defaults={"copies": old_delivery.copies},
                    )
                    if not created:
                        new_delivery.copies += old_delivery.copies
                        new_delivery.save(update_fields=["copies"])

                old_printing.delete()
                moved += 1

            shop.is_active = False
            shop.save(update_fields=["is_active"])

        return Response({
            "closed_shop": shop.pk,
            "replacement_shop": replacement.pk,
            "moved_printings": moved,
        })


class PostOfficeViewSet(viewsets.ModelViewSet):
    queryset = PostOffice.objects.all()
    serializer_class = PostOfficeSerializer


class PrintingViewSet(viewsets.ModelViewSet):
    queryset = Printing.objects.all()
    serializer_class = PrintingSerializer


class DeliveryViewSet(viewsets.ModelViewSet):
    queryset = Delivery.objects.all()
    serializer_class = DeliverySerializer

    @action(detail=False, methods=["get"], url_path="below-limit")
    def below_limit(self, request):
        try:
            limit = int(request.query_params.get("limit"))
            if limit <= 0:
                raise ValueError
        except (TypeError, ValueError):
            return Response({"detail": "Укажите положительное целое limit."}, status=400)

        deliveries = (
            Delivery.objects
            .values(
                release_id=F("printing__release_id"),
                release_number=F("printing__release__number"),
                newspaper=F("printing__release__newspaper__title"),
                post_office_number=F("post_office__number"),
            )
            .annotate(total_copies=Sum("copies"))
            .filter(total_copies__lt=limit)
            .order_by("newspaper", "release_number", "post_office_number")
        )
        return Response({"results": list(deliveries)})
