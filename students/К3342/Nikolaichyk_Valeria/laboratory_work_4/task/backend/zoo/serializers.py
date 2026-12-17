from rest_framework import serializers

from .models import Animal, AnimalKeeper, Department, Employee, HabitatZone, Species,AnimalEnclosure, Building, Enclosure,AnimalLease,Zoo, AnimalDiet, AnimalPurchase, Bird, Diet, DietType, Organization, Reptile, VeterinarianAssignment
from django.db.models import Q

class SpeciesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Species
        fields = ("id", "name", "category")

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ("id", "name")


class HabitatZoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = HabitatZone
        fields = ("id", "name", "continent", "country", "description")


class AnimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Animal
        fields = ("id", "name", "birth_date", "gender", "species", "habitat", "department")


class DepartmentAnimalsSerializer(DepartmentSerializer):
    animals = AnimalSerializer(many=True, read_only=True)

    class Meta(DepartmentSerializer.Meta):
        fields = ("id", "name", "animals")

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = ("id", "personnel_number", "full_name", "birth_date", "phone", "email")


class AnimalKeeperSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalKeeper
        fields = ("id", "animal", "employee")
        validators = [
            serializers.UniqueTogetherValidator(
                queryset=AnimalKeeper.objects.all(),
                fields=("animal", "employee"),
                message="Этот смотритель уже назначен данному животному.",
            )
        ]


class AnimalKeepersSerializer(AnimalSerializer):
    keepers = EmployeeSerializer(many=True, read_only=True)

    class Meta(AnimalSerializer.Meta):
        fields = AnimalSerializer.Meta.fields + ("keepers",)

class BuildingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Building
        fields = ("id", "name", "department")


class EnclosureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enclosure
        fields = (
            "id", "name", "building", "is_communal", "is_isolated",
            "additional_parameters",
        )


class AnimalEnclosureSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalEnclosure
        fields = ("id", "animal", "enclosure", "start_date", "end_date")

    def validate(self, attrs):
        instance = self.instance
        animal = attrs.get("animal", getattr(instance, "animal", None))
        enclosure = attrs.get("enclosure", getattr(instance, "enclosure", None))
        start = attrs.get("start_date", getattr(instance, "start_date", None))
        end = attrs.get("end_date", getattr(instance, "end_date", None))

        if end is not None and end <= start:
            raise serializers.ValidationError({
                "end_date": "Дата окончания должна быть позже даты начала."
            })

        if animal.department_id != enclosure.building.department_id:
            raise serializers.ValidationError({
                "enclosure": "Вольер должен находиться в отделе животного."
            })

        overlapping = AnimalEnclosure.objects.filter(
            Q(end_date__isnull=True) | Q(end_date__gt=start)
        )
        if end is not None:
            overlapping = overlapping.filter(start_date__lt=end)
        if instance is not None:
            overlapping = overlapping.exclude(pk=instance.pk)

        if overlapping.filter(animal=animal).exists():
            raise serializers.ValidationError({
                "animal": "У животного уже есть размещение на этот период."
            })

        if not enclosure.is_communal and overlapping.filter(enclosure=enclosure).exists():
            raise serializers.ValidationError({
                "enclosure": "Обычный вольер уже занят на этот период."
            })

        return attrs
class ZooSerializer(serializers.ModelSerializer):
    class Meta:
        model = Zoo
        fields = ("id", "name", "location")


class AnimalLeaseSerializer(serializers.ModelSerializer):
    cost = serializers.DecimalField(
        max_digits=12, decimal_places=2, min_value=0
    )

    class Meta:
        model = AnimalLease
        fields = (
            "id", "animal", "owner_zoo", "renter_zoo",
            "start_date", "end_date", "cost",
        )

    def validate(self, attrs):
        def value(field):
            return attrs.get(field, getattr(self.instance, field, None))

        if value("end_date") <= value("start_date"):
            raise serializers.ValidationError({
                "end_date": "Дата окончания должна быть позже даты начала."
            })

        if value("owner_zoo") == value("renter_zoo"):
            raise serializers.ValidationError({
                "renter_zoo": "Владелец и арендатор должны различаться."
            })

        return attrs
class AnimalProfileSerializer(serializers.ModelSerializer):
    def validate_animal(self, animal):
        if self.instance is not None and animal.pk != self.instance.animal_id:
            raise serializers.ValidationError(
                "После создания профиля животное менять нельзя."
            )
        return animal


class BirdSerializer(AnimalProfileSerializer):
    class Meta:
        model = Bird
        fields = (
            "animal",
            "wintering_code",
            "wintering_country",
            "departure_date",
            "arrival_date",
        )

    def validate(self, attrs):
        instance = self.instance

        animal = attrs.get(
            "animal", getattr(instance, "animal", None)
        )

        departure = attrs.get(
            "departure_date",
            getattr(instance, "departure_date", None)
        )

        arrival = attrs.get(
            "arrival_date",
            getattr(instance, "arrival_date", None)
        )

        if animal.species.category.strip().lower() not in (
            "птицы", "birds", "bird"
        ):
            raise serializers.ValidationError({
                "animal": "Животное должно относиться к категории птиц."
            })

        if departure and arrival and arrival <= departure:
            raise serializers.ValidationError({
                "arrival_date": "Дата прилёта должна быть позже даты улёта."
            })

        return attrs

class ReptileSerializer(AnimalProfileSerializer):
    class Meta:
        model = Reptile
        fields = (
            "animal",
            "normal_temperature",
            "hibernation_start",
            "hibernation_end",
        )

    def validate(self, attrs):
        instance = self.instance

        animal = attrs.get(
            "animal", getattr(instance, "animal", None)
        )

        start = attrs.get(
            "hibernation_start",
            getattr(instance, "hibernation_start", None)
        )

        end = attrs.get(
            "hibernation_end",
            getattr(instance, "hibernation_end", None)
        )

        if animal.species.category.strip().lower() not in (
            "рептилии", "пресмыкающиеся", "reptiles", "reptile"
        ):
            raise serializers.ValidationError({
                "animal": "Животное должно относиться к категории рептилий."
            })

        if start and end and end <= start:
            raise serializers.ValidationError({
                "hibernation_end": "Окончание спячки должно быть позже её начала."
            })

        return attrs


class DietTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DietType
        fields = ("id", "name")


class DietSerializer(serializers.ModelSerializer):
    class Meta:
        model = Diet
        fields = ("id", "name", "diet_type", "contents")

class AnimalDietSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalDiet
        fields = (
            "id", "animal", "diet",
            "start_date", "end_date"
        )

    def validate(self, attrs):
        instance = self.instance

        animal = attrs.get(
            "animal", getattr(instance, "animal", None)
        )

        start = attrs.get(
            "start_date", getattr(instance, "start_date", None)
        )

        end = attrs.get(
            "end_date", getattr(instance, "end_date", None)
        )

        if end is not None and end <= start:
            raise serializers.ValidationError({
                "end_date": "Дата окончания должна быть позже даты начала."
            })

        overlapping = AnimalDiet.objects.filter(
            animal=animal
        ).filter(
            Q(end_date__isnull=True) |
            Q(end_date__gt=start)
        )

        if end is not None:
            overlapping = overlapping.filter(
                start_date__lt=end
            )

        if instance is not None:
            overlapping = overlapping.exclude(
                pk=instance.pk
            )

        if overlapping.exists():
            raise serializers.ValidationError({
                "animal": "На этот период животному уже назначен рацион."
            })

        return attrs


class VeterinarianAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = VeterinarianAssignment
        fields = ("id", "animal", "employee")
        validators = [
            serializers.UniqueTogetherValidator(
                queryset=VeterinarianAssignment.objects.all(),
                fields=("animal", "employee"),
                message="Этот ветеринар уже назначен данному животному.",
            )
        ]


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ("id", "name")


class AnimalPurchaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalPurchase
        fields = ("id", "animal", "seller", "acquisition_date")