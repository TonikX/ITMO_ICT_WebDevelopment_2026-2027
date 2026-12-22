from rest_framework import serializers

from .models import Delivery, Newspaper, PostOffice, Printing, PrintShop, Release


class ReleasePrintingSerializer(serializers.ModelSerializer):
    print_shop_name = serializers.CharField(source="print_shop.name", read_only=True)

    class Meta:
        model = Printing
        fields = ("id", "print_shop", "print_shop_name", "copies")


class ReleaseSerializer(serializers.ModelSerializer):
    number = serializers.IntegerField(min_value=1)
    printings = ReleasePrintingSerializer(many=True, read_only=True)

    class Meta:
        model = Release
        fields = "__all__"


class NewspaperSerializer(serializers.ModelSerializer):
    releases = ReleaseSerializer(many=True, read_only=True)

    class Meta:
        model = Newspaper
        fields = "__all__"


class PrintShopSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrintShop
        fields = "__all__"
        read_only_fields = ("is_active",)


class PostOfficeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostOffice
        fields = "__all__"


class PrintingSerializer(serializers.ModelSerializer):
    copies = serializers.IntegerField(min_value=1)

    class Meta:
        model = Printing
        fields = "__all__"

    def validate_print_shop(self, shop):
        if not shop.is_active:
            raise serializers.ValidationError("Типография закрыта.")
        return shop


class DeliverySerializer(serializers.ModelSerializer):
    copies = serializers.IntegerField(min_value=1)

    class Meta:
        model = Delivery
        fields = "__all__"
