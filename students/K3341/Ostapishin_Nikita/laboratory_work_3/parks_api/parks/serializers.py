from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import (
    Company,
    Decorator,
    Site,
    Zone,
    Species,
    Plant,
    Employee,
    CareAssignment,
    WateringRule,
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ["id", "username", "email", "first_name", "last_name"]
        read_only_fields = ["id", "username"]


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = "__all__"


class DecoratorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Decorator
        fields = "__all__"


class SiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Site
        fields = "__all__"

    def validate(self, data):
        serviced = data.get(
            "is_serviced", self.instance.is_serviced if self.instance else True
        )
        details = data.get(
            "contract_details", self.instance.contract_details if self.instance else ""
        )
        if serviced and not details.strip():
            raise serializers.ValidationError(
                {"contract_details": "Укажите реквизиты договора"}
            )
        return data


class ZoneSerializer(serializers.ModelSerializer):
    site_name = serializers.CharField(source="site.name", read_only=True)

    class Meta:
        model = Zone
        fields = "__all__"


class SpeciesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Species
        fields = "__all__"


class PlantSerializer(serializers.ModelSerializer):
    species_name = serializers.CharField(source="species.name", read_only=True)
    zone_name = serializers.CharField(source="zone.name", read_only=True)
    site_name = serializers.CharField(source="zone.site.name", read_only=True)
    age = serializers.IntegerField(read_only=True)

    class Meta:
        model = Plant
        fields = "__all__"

    def validate_planted_on(self, value):
        from datetime import date

        if value > date.today():
            raise serializers.ValidationError("Дата высадки ещё не наступила")
        return value


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = "__all__"


class CareAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = CareAssignment
        fields = "__all__"

    def validate(self, data):
        plant = data.get("plant", self.instance.plant if self.instance else None)
        day = data.get("date", self.instance.date if self.instance else None)
        if plant and day and day < plant.planted_on:
            raise serializers.ValidationError(
                "Дата не может быть раньше высадки растения"
            )
        return data


class WateringRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = WateringRule
        fields = "__all__"

    def validate(self, data):
        minimum = data.get("min_age", self.instance.min_age if self.instance else 0)
        maximum = data.get("max_age", self.instance.max_age if self.instance else None)
        if maximum is not None and minimum > maximum:
            raise serializers.ValidationError("Неправильный диапазон возраста")
        return data


class SiteDetailSerializer(serializers.ModelSerializer):
    zones = ZoneSerializer(many=True, read_only=True)
    decorators = DecoratorSerializer(many=True, read_only=True)

    class Meta:
        model = Site
        fields = [
            "id",
            "name",
            "address",
            "is_serviced",
            "contract_details",
            "zones",
            "decorators",
        ]


class PlantDetailSerializer(PlantSerializer):
    watering_rules = serializers.SerializerMethodField()

    def get_watering_rules(self, plant):
        age = plant.age
        rules = (
            plant.species.watering_rules.filter(min_age__lte=age, max_age__gte=age)
            .order_by("season", "-min_age", "id")
            .distinct("season")
        )
        return WateringRuleSerializer(rules, many=True).data
