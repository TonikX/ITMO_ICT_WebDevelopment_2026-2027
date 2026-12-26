from django.db import transaction
from rest_framework import serializers

from . import models


def model_serializer(model, fields):
    meta = type("Meta", (), {"model": model, "fields": fields})
    return type(f"{model.__name__}Serializer", (serializers.ModelSerializer,), {"Meta": meta})


BuildingSerializer = model_serializer(models.Building, ("id", "department", "name", "season"))
CageSerializer = model_serializer(
    models.Cage,
    (
        "id",
        "department",
        "building",
        "code",
        "shared",
        "isolated",
        "has_pool",
        "has_room",
        "equipment",
    ),
)
HabitatSerializer = model_serializer(
    models.Habitat, ("id", "name", "continent", "country", "description")
)
SellerSerializer = model_serializer(models.Seller, ("id", "name"))
DietTypeSerializer = model_serializer(models.DietType, ("id", "name"))
DietSerializer = model_serializer(models.Diet, ("id", "type", "name", "version", "food"))
ZooSerializer = model_serializer(models.Zoo, ("id", "name", "city"))
CageStaySerializer = model_serializer(models.CageStay, ("cage", "start_date", "end_date"))
AnimalDietSerializer = model_serializer(models.AnimalDiet, ("diet", "start_date", "end_date"))
WinterTripSerializer = model_serializer(models.WinterTrip, ("place", "leave_date", "return_date"))
HibernationSerializer = model_serializer(models.Hibernation, ("start_date", "end_date"))
RentalSerializer = model_serializer(
    models.Rental, ("zoo", "direction", "start_date", "end_date", "cost")
)


class StaffSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Staff
        fields = (
            "staff_no",
            "last_name",
            "first_name",
            "middle_name",
            "birth_date",
            "job",
            "phone",
            "email",
        )

    def validate_staff_no(self, value):
        if self.instance and value != self.instance.pk:
            raise serializers.ValidationError("Табельный номер нельзя менять.")
        return value


class WinterPlaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.WinterPlace
        fields = ("code", "country")

    def validate_code(self, value):
        if self.instance and value != self.instance.pk:
            raise serializers.ValidationError("Код места зимовки нельзя менять.")
        return value


class DepartmentSerializer(serializers.ModelSerializer):
    cages = CageSerializer(many=True, read_only=True)

    class Meta:
        model = models.Department
        fields = ("id", "name", "cages")


class AnimalSerializer(serializers.ModelSerializer):
    history_fields = ("cage_stays", "diet_history", "winter_trips", "hibernations", "rentals")

    staff = StaffSerializer(many=True, read_only=True)
    staff_ids = serializers.PrimaryKeyRelatedField(
        source="staff", queryset=models.Staff.objects.all(), many=True, write_only=True
    )
    cage_stays = CageStaySerializer(many=True)
    diet_history = AnimalDietSerializer(many=True)
    winter_trips = WinterTripSerializer(many=True, required=False)
    hibernations = HibernationSerializer(many=True, required=False)
    rentals = RentalSerializer(many=True, required=False)

    class Meta:
        model = models.Animal
        fields = (
            "id",
            "name",
            "birth_date",
            "sex",
            "kind",
            "habitat",
            "department",
            "temp_c",
            "arrival_date",
            "owned_since",
            "seller",
            "staff",
            "staff_ids",
            "cage_stays",
            "diet_history",
            "winter_trips",
            "hibernations",
            "rentals",
        )

    def validate(self, attrs):
        # DRF allows missing fields at any depth on PATCH. Each submitted row is a full record.
        for key in self.history_fields:
            required = [
                name for name, field in self.fields[key].child.fields.items() if field.required
            ]
            for row in attrs.get(key, ()):
                missing = [name for name in required if name not in row]
                if missing:
                    raise serializers.ValidationError({key: f"Укажите поля: {', '.join(missing)}."})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        return self.save_animal(None, validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        instance = models.Animal.objects.select_for_update().get(pk=instance.pk)
        return self.save_animal(instance, validated_data)

    def save_animal(self, instance, data):
        histories = {key: data.pop(key) for key in self.history_fields if key in data}
        staff = data.pop("staff", None)
        animal = super().create(data) if instance is None else super().update(instance, data)

        for key, rows in histories.items():
            relation = getattr(animal, key)
            relation.all().delete()
            if key == "cage_stays":
                for row in rows:
                    row.update(department_id=animal.department_id, shared=row["cage"].shared)
            relation.bulk_create([relation.model(animal=animal, **row) for row in rows])

        if staff is not None:
            staff = models.Staff.objects.select_for_update().filter(
                pk__in=[member.pk for member in staff]
            )
            links = models.AnimalStaff.objects.filter(animal=animal)
            links.delete()
            models.AnimalStaff.objects.bulk_create(
                [
                    models.AnimalStaff(animal=animal, staff=member, job=member.job)
                    for member in staff
                ]
            )
        return animal
