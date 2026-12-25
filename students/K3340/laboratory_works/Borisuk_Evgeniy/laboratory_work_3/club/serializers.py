"""Writable catalog forms and nested read representations."""

from rest_framework import serializers

from accounts.models import User
from api.common import StrictInputMixin
from club.models import BilliardType, OpeningHours, Table, Tariff
from club.services import save_catalog


class CatalogSerializer(StrictInputMixin, serializers.ModelSerializer):
    def create(self, validated_data):
        return save_catalog(self.Meta.model(), validated_data)

    def update(self, instance, validated_data):
        return save_catalog(instance, validated_data)


class BilliardTypeSerializer(CatalogSerializer):
    class Meta:
        model = BilliardType
        fields = ["id", "name", "description"]


class TariffSerializer(CatalogSerializer):
    class Meta:
        model = Tariff
        fields = ["id", "code", "name", "hourly_price", "is_active", "created_at"]

    def get_fields(self):
        fields = super().get_fields()
        immutable = ["is_active"] if self.instance is None else ["code", "name", "hourly_price"]
        for name in immutable:
            fields[name].read_only = True
        return fields


class TableSerializer(CatalogSerializer):
    class Meta:
        model = Table
        fields = ["id", "number", "billiard_type", "tariff", "description", "is_active"]


class OpeningHoursSerializer(CatalogSerializer):
    class Meta:
        model = OpeningHours
        fields = ["weekday", "is_closed", "opens_at", "closes_at"]
        read_only_fields = ["weekday"]


class BilliardTypeTablesSerializer(BilliardTypeSerializer):
    tables = TableSerializer(many=True, read_only=True, source="visible_tables")

    class Meta(BilliardTypeSerializer.Meta):
        fields = [*BilliardTypeSerializer.Meta.fields, "tables"]


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "first_name", "last_name"]


class TableClientsSerializer(serializers.ModelSerializer):
    clients = ClientSerializer(many=True, read_only=True, source="unique_clients")

    class Meta:
        model = Table
        fields = ["id", "number", "clients"]
