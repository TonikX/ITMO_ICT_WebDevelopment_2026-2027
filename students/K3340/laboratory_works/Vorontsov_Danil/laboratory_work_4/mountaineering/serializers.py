from djoser.serializers import UserSerializer
from rest_framework import serializers

from .models import Ascent, Climber, Club, Mountain, Participation


class ClubSerializer(serializers.ModelSerializer):
    class Meta:
        model = Club
        fields = ["id", "name", "country", "city", "contact_name", "email", "phone"]


class ClimberSerializer(serializers.ModelSerializer):
    class Meta:
        model = Climber
        fields = ["id", "club", "full_name", "address"]


class MountainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mountain
        fields = ["id", "name", "height_m", "country", "region"]


class AscentSerializer(serializers.ModelSerializer):
    planned_duration = serializers.DurationField(read_only=True)
    actual_duration = serializers.DurationField(read_only=True)

    class Meta:
        model = Ascent
        fields = [
            "id", "mountain", "organizer_club", "route_description",
            "planned_start_at", "planned_end_at", "planned_duration",
            "actual_start_at", "actual_end_at", "actual_duration", "group_success", "group_notes",
        ]

    def validate(self, attrs):
        def value(name):
            return attrs.get(name, getattr(self.instance, name, None))

        planned_start = value("planned_start_at")
        planned_end = value("planned_end_at")
        actual_start = value("actual_start_at")
        actual_end = value("actual_end_at")
        group_success = value("group_success")

        if planned_end < planned_start:
            raise serializers.ValidationError({"planned_end_at": "Окончание раньше начала."})
        if actual_end and (not actual_start or actual_end < actual_start):
            raise serializers.ValidationError({"actual_end_at": "Укажите фактические даты в правильном порядке."})
        if actual_end and group_success is None:
            raise serializers.ValidationError({"group_success": "Укажите итог группы."})
        if not actual_end and group_success is not None:
            raise serializers.ValidationError({"group_success": "Сначала укажите фактическое окончание."})

        if actual_end:
            if self.instance is None or not self.instance.participations.exists():
                raise serializers.ValidationError({"actual_end_at": "Сначала добавьте участников."})
            if self.instance.participations.filter(summit_reached__isnull=True).exists():
                raise serializers.ValidationError({"actual_end_at": "Укажите результат каждого участника."})
        if self.instance and not actual_start and self.instance.participations.filter(
            summit_reached__isnull=False
        ).exists():
            raise serializers.ValidationError({"actual_start_at": "Сохранены результаты участников."})
        return attrs


class MountainDetailSerializer(MountainSerializer):
    ascents = AscentSerializer(many=True, read_only=True)

    class Meta(MountainSerializer.Meta):
        fields = [*MountainSerializer.Meta.fields, "ascents"]


class ParticipationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Participation
        fields = ["id", "ascent", "climber", "summit_reached", "incident"]
        validators = []

    def validate(self, attrs):
        if self.instance:
            for field in ("ascent", "climber"):
                if field in attrs and attrs[field].pk != getattr(self.instance, f"{field}_id"):
                    raise serializers.ValidationError({field: "Создайте новую запись об участии."})
            ascent = self.instance.ascent
        else:
            ascent = Ascent.objects.select_for_update().filter(pk=attrs["ascent"].pk).first()
            if ascent is None or ascent.actual_end_at:
                raise serializers.ValidationError({"ascent": "Восхождение завершено или удалено."})
            if ascent.participations.filter(climber=attrs["climber"]).exists():
                raise serializers.ValidationError({"climber": "Альпинист уже есть в группе."})
            attrs["ascent"] = ascent

        reached = attrs.get("summit_reached", getattr(self.instance, "summit_reached", None))
        if reached is not None and not ascent.actual_start_at:
            raise serializers.ValidationError({"summit_reached": "Сначала укажите фактическое начало."})
        if reached is None and ascent.actual_end_at:
            raise serializers.ValidationError({"summit_reached": "У завершённого восхождения нужен результат."})
        return attrs


class ParticipantDetailSerializer(serializers.ModelSerializer):
    climber = ClimberSerializer(read_only=True)

    class Meta:
        model = Participation
        fields = ["id", "climber", "summit_reached", "incident"]


class AscentDetailSerializer(AscentSerializer):
    participants = ParticipantDetailSerializer(source="participations", many=True, read_only=True)

    class Meta(AscentSerializer.Meta):
        fields = [*AscentSerializer.Meta.fields, "participants"]


class PeriodSerializer(serializers.Serializer):
    date_from = serializers.DateField()
    date_to = serializers.DateField()

    def validate(self, attrs):
        if attrs["date_to"] < attrs["date_from"]:
            raise serializers.ValidationError({"date_to": "Конец периода раньше начала."})
        return attrs



class ProfileSerializer(UserSerializer):
    class Meta(UserSerializer.Meta):
        fields = ("id", "username", "email", "is_staff")
        read_only_fields = ("id", "username", "is_staff")
