from datetime import timedelta

from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework import serializers

from . import models


def check_birth(animal, field, date):
    if date is not None and date < animal.birth_date:
        raise serializers.ValidationError({field: "Дата не может быть раньше рождения животного."})


def active_on(day):
    return Q(start_date__lte=day) & (Q(end_date__isnull=True) | Q(end_date__gte=day))


class HabitatSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Habitat
        fields = "__all__"


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Department
        fields = "__all__"


class BuildingSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Building
        fields = "__all__"

    def validate_department(self, department):
        if self.instance and self.instance.enclosures.exclude(department=department).exists():
            raise serializers.ValidationError("Сначала перенесите вольеры здания.")
        return department


class EnclosureSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Enclosure
        fields = "__all__"

    def validate(self, attrs):
        building = attrs.get("building", getattr(self.instance, "building", None))
        department = attrs.get("department", getattr(self.instance, "department", None))
        if building and building.department_id != department.pk:
            raise serializers.ValidationError({"building": "Здание должно относиться к отделу вольера."})
        if self.instance and self.instance.placements.exclude(animal__department=department).exists():
            raise serializers.ValidationError({"department": "Вольер связан с животными другого отдела."})
        if self.instance and self.instance.shared and attrs.get("shared") is False:
            periods = list(self.instance.placements.order_by("start_date").values_list("start_date", "end_date"))
            for (_, end), (next_start, _) in zip(periods, periods[1:]):
                if end is None or end >= next_start:
                    raise serializers.ValidationError({"shared": "Вольер использовался для совместного размещения."})
        return attrs


class DepartmentDetailSerializer(DepartmentSerializer):
    enclosures = EnclosureSerializer(many=True, read_only=True)


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Employee
        fields = "__all__"


class AnimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Animal
        exclude = ["employees"]

    def validate_birth_date(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("Дата рождения не может быть в будущем.")
        return value

    def validate(self, attrs):
        if not self.instance:
            return attrs
        animal = self.instance
        birth = attrs.get("birth_date", animal.birth_date)
        if birth > animal.birth_date and (
            animal.placements.filter(start_date__lt=birth).exists()
            or animal.diet_assignments.filter(start_date__lt=birth).exists()
            or animal.leases.filter(start_date__lt=birth).exists()
            or animal.migrations.filter(departure_date__lt=birth).exists()
            or models.ReptileProfile.objects.filter(animal=animal, hibernation_start__lt=birth).exists()
            or models.Purchase.objects.filter(animal=animal, received_on__lt=birth).exists()
        ):
            raise serializers.ValidationError({"birth_date": "Есть записи, предшествующие этой дате рождения."})
        department = attrs.get("department", animal.department)
        if animal.placements.exclude(enclosure__department=department).exists():
            raise serializers.ValidationError({"department": "В истории есть размещения в другом отделе."})
        kind = attrs.get("kind", animal.kind)
        if kind != models.Animal.Kind.BIRD and animal.migrations.exists():
            raise serializers.ValidationError({"kind": "У животного есть записи о зимовке птицы."})
        if kind != models.Animal.Kind.REPTILE and hasattr(animal, "reptile_profile"):
            raise serializers.ValidationError({"kind": "У животного есть карточка рептилии."})
        ownership = attrs.get("ownership", animal.ownership)
        if ownership == models.Animal.Ownership.LEASED and hasattr(animal, "purchase"):
            raise serializers.ValidationError({"ownership": "У животного есть запись о покупке."})
        if ownership != animal.ownership:
            today = timezone.localdate()
            if ownership == models.Animal.Ownership.LEASED:
                raise serializers.ValidationError({"ownership": "Входящую аренду оформляют вместе с новой карточкой."})
            if animal.leases.filter(end_date__gte=today).exists():
                raise serializers.ValidationError({"ownership": "Проверьте действующие и будущие договоры."})
        return attrs


class AssignedEmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Employee
        fields = ["id", "full_name", "role"]


class AnimalDetailSerializer(AnimalSerializer):
    employees = AssignedEmployeeSerializer(many=True, read_only=True)

    class Meta(AnimalSerializer.Meta):
        fields = "__all__"
        exclude = None


def overlaps(queryset, start, end):
    queryset = queryset.filter(Q(end_date__isnull=True) | Q(end_date__gte=start))
    if end is not None:
        queryset = queryset.filter(start_date__lte=end)
    return queryset.exists()


class PeriodSerializer(serializers.ModelSerializer):
    def value(self, attrs, field):
        return attrs.get(field, getattr(self.instance, field, None))

    def validate(self, attrs):
        animal = models.Animal.objects.select_for_update().get(pk=self.value(attrs, "animal").pk)
        attrs["animal"] = animal
        start = self.value(attrs, "start_date")
        end = self.value(attrs, "end_date")
        check_birth(animal, "start_date", start)
        if end is not None and end < start:
            raise serializers.ValidationError({"end_date": "Окончание периода должно быть не раньше начала."})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        if hasattr(self, "previous"):
            self.previous.end_date = validated_data["start_date"] - timedelta(days=1)
            self.previous.save(update_fields=["end_date"])
        return super().create(validated_data)


class AssignmentPeriodSerializer(PeriodSerializer):
    replace_current = serializers.BooleanField(
        required=False, write_only=True, label="Закрыть прежний период накануне нового",
    )

    def validate(self, attrs):
        super().validate(attrs)
        start = self.value(attrs, "start_date")
        end = self.value(attrs, "end_date")
        periods = self.Meta.model.objects.filter(animal=attrs["animal"]).exclude(pk=getattr(self.instance, "pk", None))
        if attrs.pop("replace_current", False):
            if self.instance or start > timezone.localdate() or (end and end < timezone.localdate()):
                raise serializers.ValidationError({"replace_current": "Создайте период, действующий сегодня."})
            self.previous = periods.filter(active_on(timezone.localdate()), start_date__lt=start).first()
            if not self.previous:
                raise serializers.ValidationError({"replace_current": "Нет более раннего действующего периода."})
            periods = periods.exclude(pk=self.previous.pk)
        if overlaps(periods, start, end):
            raise serializers.ValidationError({"animal": "Периоды одного животного не должны пересекаться."})
        return attrs


class PlacementSerializer(AssignmentPeriodSerializer):
    class Meta:
        model = models.Placement
        fields = "__all__"

    def validate(self, attrs):
        super().validate(attrs)
        animal = attrs["animal"]
        enclosure = self.value(attrs, "enclosure")
        enclosure = models.Enclosure.objects.select_for_update().get(pk=enclosure.pk)
        start = self.value(attrs, "start_date")
        end = self.value(attrs, "end_date")
        if animal.department_id != enclosure.department_id:
            raise serializers.ValidationError({"enclosure": "Вольер должен находиться в отделе животного."})
        if overlaps(animal.leases.filter(direction=models.Lease.Direction.OUTGOING), start, end):
            raise serializers.ValidationError({"animal": "На этот период животное передано другому зоопарку."})
        periods = enclosure.placements.exclude(pk=getattr(self.instance, "pk", None))
        if hasattr(self, "previous"):
            periods = periods.exclude(pk=self.previous.pk)
        if not enclosure.shared and overlaps(periods, start, end):
            raise serializers.ValidationError({"enclosure": "Вольер занят в этот период."})
        return attrs


class DietTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.DietType
        fields = "__all__"


class DietSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Diet
        fields = "__all__"


class DietAssignmentSerializer(AssignmentPeriodSerializer):
    class Meta:
        model = models.DietAssignment
        fields = "__all__"


class WinteringSiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.WinteringSite
        fields = "__all__"


class BirdMigrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.BirdMigration
        fields = "__all__"

    def validate(self, attrs):
        animal = attrs.get("animal", getattr(self.instance, "animal", None))
        start = attrs.get("departure_date", getattr(self.instance, "departure_date", None))
        end = attrs.get("arrival_date", getattr(self.instance, "arrival_date", None))
        animal = models.Animal.objects.select_for_update().get(pk=animal.pk)
        check_birth(animal, "departure_date", start)
        if animal.kind != models.Animal.Kind.BIRD:
            raise serializers.ValidationError({"animal": "Запись о зимовке доступна только для птиц."})
        if end < start:
            raise serializers.ValidationError({"arrival_date": "Дата прилёта должна быть не раньше даты улёта."})
        periods = animal.migrations.exclude(pk=getattr(self.instance, "pk", None))
        if periods.filter(departure_date__lte=end, arrival_date__gte=start).exists():
            raise serializers.ValidationError({"departure_date": "Периоды зимовки птицы пересекаются."})
        return attrs


class ReptileProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.ReptileProfile
        fields = "__all__"

    def validate(self, attrs):
        animal = attrs.get("animal", getattr(self.instance, "animal", None))
        start = attrs.get("hibernation_start", getattr(self.instance, "hibernation_start", None))
        end = attrs.get("hibernation_end", getattr(self.instance, "hibernation_end", None))
        animal = models.Animal.objects.select_for_update().get(pk=animal.pk)
        check_birth(animal, "hibernation_start", start)
        if animal.kind != models.Animal.Kind.REPTILE:
            raise serializers.ValidationError({"animal": "Карточка доступна только для рептилий."})
        if (start is None) != (end is None) or (start is not None and end < start):
            raise serializers.ValidationError({"hibernation_end": "Укажите обе даты спячки в правильном порядке."})
        return attrs


class AnimalEmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.AnimalEmployee
        fields = "__all__"

    def validate_employee(self, employee):
        return models.Employee.objects.select_for_update().get(pk=employee.pk)


class ZooSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Zoo
        fields = "__all__"


class LeaseSerializer(PeriodSerializer):
    release_enclosure = serializers.BooleanField(
        required=False, write_only=True, label="Закрыть размещение накануне передачи",
    )

    class Meta:
        model = models.Lease
        fields = "__all__"

    def validate(self, attrs):
        super().validate(attrs)
        animal = attrs["animal"]
        start = self.value(attrs, "start_date")
        end = self.value(attrs, "end_date")
        periods = models.Lease.objects.filter(animal=animal).exclude(pk=getattr(self.instance, "pk", None))
        if overlaps(periods, start, end):
            raise serializers.ValidationError({"animal": "У животного уже есть договор на этот период."})
        direction = self.value(attrs, "direction")
        incoming = direction == models.Lease.Direction.INCOMING
        if incoming != (animal.ownership == models.Animal.Ownership.LEASED):
            raise serializers.ValidationError({"direction": "Направление аренды не соответствует статусу животного."})
        placements = animal.placements.all()
        if attrs.pop("release_enclosure", False):
            if self.instance or incoming or start < timezone.localdate():
                raise serializers.ValidationError({"release_enclosure": "Укажите новую исходящую аренду с сегодняшней или будущей даты."})
            self.previous = placements.filter(active_on(start), start_date__lt=start).first()
            if self.previous is None:
                raise serializers.ValidationError({"release_enclosure": "Нет более раннего размещения на эту дату."})
            placements = placements.exclude(pk=self.previous.pk)
        if not incoming and overlaps(placements, start, end):
            raise serializers.ValidationError({"animal": "На этот период уже есть размещение в местном вольере."})
        return attrs


class PurchaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Purchase
        fields = "__all__"

    def validate(self, attrs):
        animal = attrs.get("animal", getattr(self.instance, "animal", None))
        animal = models.Animal.objects.select_for_update().get(pk=animal.pk)
        check_birth(animal, "received_on", attrs.get("received_on", getattr(self.instance, "received_on", None)))
        if animal.ownership != models.Animal.Ownership.OWNED:
            raise serializers.ValidationError({"animal": "Покупка оформляется для собственного животного."})
        return attrs


class AnimalCreateSerializer(AnimalSerializer):
    keepers = serializers.PrimaryKeyRelatedField(
        many=True, queryset=models.Employee.objects.filter(role=models.Employee.Role.KEEPER),
        write_only=True, label="Смотрители (не менее двух)",
    )
    enclosure = serializers.PrimaryKeyRelatedField(queryset=models.Enclosure.objects.all(), write_only=True)
    diet = serializers.PrimaryKeyRelatedField(queryset=models.Diet.objects.all(), write_only=True)
    start_date = serializers.DateField(default=timezone.localdate, write_only=True, label="Дата поступления")
    zoo = serializers.PrimaryKeyRelatedField(
        queryset=models.Zoo.objects.all(), required=False, write_only=True, label="Зоопарк-владелец",
    )
    end_date = serializers.DateField(required=False, write_only=True, label="Окончание аренды")
    total_cost = serializers.DecimalField(
        max_digits=12, decimal_places=2, min_value=0, required=False, write_only=True, label="Стоимость аренды",
    )

    def validate(self, attrs):
        keepers = attrs["keepers"]
        if len(keepers) < 2 or len({person.pk for person in keepers}) != len(keepers):
            raise serializers.ValidationError({"keepers": "Выберите минимум двух разных смотрителей без повторов."})
        today = timezone.localdate()
        if not attrs["birth_date"] <= attrs["start_date"] <= today:
            raise serializers.ValidationError({"start_date": "Укажите дату от рождения до сегодняшнего дня."})
        lease_fields = {"zoo", "end_date", "total_cost"}
        if attrs["ownership"] == models.Animal.Ownership.LEASED:
            missing = lease_fields.difference(attrs)
            if missing:
                raise serializers.ValidationError({key: "Заполните условия входящей аренды." for key in missing})
            if attrs["end_date"] < today:
                raise serializers.ValidationError({"end_date": "Договор должен действовать сегодня."})
        elif lease_fields.intersection(attrs):
            raise serializers.ValidationError({"ownership": "Условия входящей аренды нужны только для leased."})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        keepers = validated_data.pop("keepers")
        enclosure = validated_data.pop("enclosure")
        diet = validated_data.pop("diet")
        start = validated_data.pop("start_date")
        zoo = validated_data.pop("zoo", None)
        end = validated_data.pop("end_date", None)
        cost = validated_data.pop("total_cost", None)
        locked = models.Employee.objects.select_for_update().filter(
            pk__in=[employee.pk for employee in keepers], role=models.Employee.Role.KEEPER,
        ).order_by("pk")
        if len(locked) != len(keepers):
            raise serializers.ValidationError({"keepers": "Обновите список смотрителей."})
        animal = super().create(validated_data)
        placement = PlacementSerializer(data={
            "animal": animal.pk, "enclosure": enclosure.pk, "start_date": start,
        })
        placement.is_valid(raise_exception=True)
        placement.save()
        animal.diet_assignments.create(diet=diet, start_date=start)
        animal.employees.add(*locked)
        if zoo:
            animal.leases.create(zoo=zoo, direction=models.Lease.Direction.INCOMING,
                                 start_date=start, end_date=end, total_cost=cost)
        return animal


class ReportDateSerializer(serializers.Serializer):
    date = serializers.DateField(required=False, default=timezone.localdate)


class LeaseTotalSerializer(serializers.Serializer):
    animal_count = serializers.IntegerField()
    total_cost = serializers.DecimalField(max_digits=20, decimal_places=2)


class LeaseZooTotalSerializer(LeaseTotalSerializer):
    zoo_id = serializers.IntegerField()
    zoo_name = serializers.CharField(source="zoo__name")


class LeaseGroupTotalSerializer(LeaseTotalSerializer):
    group_name = serializers.CharField(source="animal__group_name")
