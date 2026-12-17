from rest_framework import serializers

from .models import (
    AnimalSpecies,
    HabitatZone,
    Animal,
    DietType,
    Diet,
    AnimalDiet,
    Department,
    Building,
    Enclosure,
    Feature,
    EnclosureFeature,
    AnimalPlacement,
    Employee,
    Keeper,
    Veterinarian,
    AnimalKeeper,
    AnimalVeterinarian,
    BirdWintering,
    AnimalHibernation,
    Organization,
    AnimalPurchase,
    AnimalRental,
    ZooSystemSettings
)


def effective_value(serializer, attrs, field):
    """Return incoming value or the current instance value for PATCH validation."""
    if field in attrs:
        return attrs[field]
    if serializer.instance is not None:
        return getattr(serializer.instance, field, None)
    return None



# ============================================================
# Animal Species

class AnimalSpeciesSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalSpecies
        fields = [
            'id_species',
            'name_species',
            'animal_class',
            'descr_species',
            'normal_temp',
        ]


class AnimalShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Animal
        fields = [
            'id_animal',
            'name',
            'birth_date',
            'gender',
        ]


class AnimalSpeciesDetailSerializer(serializers.ModelSerializer):
    animals = AnimalShortSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = AnimalSpecies
        fields = [
            'id_species',
            'name_species',
            'animal_class',
            'descr_species',
            'normal_temp',
            'animals',
        ]


# ============================================================
# Habitat

class HabitatZoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = HabitatZone
        fields = [
            'id_habitat_zone',
            'name_habitat_zone',
            'continent',
            'country_habitat',
            'description_habitat_zone',
        ]


# Animal
# ============================================================

class AnimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Animal
        fields = [
            'id_animal',
            'name',
            'birth_date',
            'gender',
            'care_notes',
            'habitat_zone',
            'species',
        ]


# ============================================================
# Diet

class DietTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DietType
        fields = [
            'id',
            'name_diet_type',
            'descr_diet_type',
        ]


class DietSerializer(serializers.ModelSerializer):
    class Meta:
        model = Diet
        fields = [
            'id_diet',
            'num_diet',
            'name_diet',
            'diet_type',
            'descr_diet',
        ]


class AnimalDietSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalDiet
        fields = [
            'id',
            'animal',
            'start_diet',
            'diet',
            'end_diet',
        ]
        read_only_fields = ['id']

    def validate(self, attrs):
        start = effective_value(self, attrs, 'start_diet')
        end = effective_value(self, attrs, 'end_diet')

        if start and end and end < start:
            raise serializers.ValidationError(
                'end_diet must be greater than or equal to start_diet.'
            )

        return attrs


class AnimalDietNestedSerializer(serializers.ModelSerializer):
    animal = AnimalShortSerializer(read_only=True)

    class Meta:
        model = AnimalDiet
        fields = [
            'animal',
            'start_diet',
            'end_diet',
        ]


class DietDetailSerializer(serializers.ModelSerializer):
    animal_diets = AnimalDietNestedSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Diet
        fields = [
            'id_diet',
            'num_diet',
            'name_diet',
            'diet_type',
            'descr_diet',
            'animal_diets',
        ]

# ============================================================
# Department / Building / Enclosure

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = [
            'id_dept',
            'name_dept',
            'descr_dept',
        ]


class BuildingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Building
        fields = [
            'id_building',
            'name_building',
            'building_type',
            'department',
        ]


class EnclosureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enclosure
        fields = [
            'id_enclosure',
            'num_enclosure',
            'building',
            'type_enclosure',
            'is_isolated',
        ]


# ============================================================
# Features

class FeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feature
        fields = [
            'id_feature',
            'name_feature',
        ]


class EnclosureFeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = EnclosureFeature
        fields = [
            'id',
            'enclosure',
            'feature',
        ]
        read_only_fields = ['id']


# ============================================================
# Animal Placement

class AnimalPlacementSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalPlacement
        fields = [
            'id',
            'animal',
            'enclosure',
            'start_placement',
            'end_placement',
        ]
        read_only_fields = ['id']

    def validate(self, attrs):
        start = effective_value(self, attrs, 'start_placement')
        end = effective_value(self, attrs, 'end_placement')

        if start and end and end < start:
            raise serializers.ValidationError(
                'end_placement must be greater than or equal to start_placement.'
            )

        return attrs


# ============================================================
# Employees

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = [
            'id_employee',
            'num_employee',
            'full_name',
            'birth_date_emp',
            'phone',
            'email',
        ]


class KeeperSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)

    class Meta:
        model = Keeper
        fields = [
            'employee',
            'employee_name',
        ]


class VeterinarianSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)

    class Meta:
        model = Veterinarian
        fields = [
            'employee',
            'employee_name',
        ]


# ============================================================
# Animal - Keeper / Veterinarian

class AnimalKeeperSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalKeeper
        fields = [
            'id',
            'animal',
            'keeper',
            'keeper_start',
            'keeper_end',
        ]
        read_only_fields = ['id']

    def validate(self, attrs):
        start = effective_value(self, attrs, 'keeper_start')
        end = effective_value(self, attrs, 'keeper_end')

        if start and end and end < start:
            raise serializers.ValidationError(
                'keeper_end must be greater than or equal to keeper_start.'
            )

        return attrs


class AnimalVeterinarianSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalVeterinarian
        fields = [
            'id',
            'animal',
            'veterinarian',
            'vet_start',
            'vet_end',
        ]
        read_only_fields = ['id']

    def validate(self, attrs):
        start = effective_value(self, attrs, 'vet_start')
        end = effective_value(self, attrs, 'vet_end')

        if start and end and end < start:
            raise serializers.ValidationError(
                'vet_end must be greater than or equal to vet_start.'
            )

        return attrs


# ============================================================
# Bird Wintering

class BirdWinteringSerializer(serializers.ModelSerializer):
    class Meta:
        model = BirdWintering
        fields = [
            'id_wintering',
            'animal',
            'code',
            'country_wintering',
            'departure_date',
            'arrival_date',
        ]
        read_only_fields = [
            'id_wintering',
        ]

    def validate_animal(self, animal):
        if animal.species.animal_class != AnimalSpecies.AnimalClass.BIRD:
            raise serializers.ValidationError(
                'Only animals of the BIRD class can have wintering records.'
            )

        return animal

    def validate(self, attrs):
        departure = effective_value(self, attrs, 'departure_date')
        arrival = effective_value(self, attrs, 'arrival_date')

        if departure and arrival and arrival < departure:
            raise serializers.ValidationError(
                'arrival_date must be greater than or equal to departure_date.'
            )

        return attrs


# ============================================================
# Animal Hibernation

class AnimalHibernationSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalHibernation
        fields = [
            'id_hibernation',
            'animal',
            'start_hibernation',
            'end_hibernation',
        ]
        read_only_fields = [
            'id_hibernation',
        ]

    def validate(self, attrs):
        animal = effective_value(self, attrs, 'animal')
        start = effective_value(self, attrs, 'start_hibernation')
        end = effective_value(self, attrs, 'end_hibernation')

        # Проверка вида животного
        if animal and animal.species.animal_class == AnimalSpecies.AnimalClass.BIRD:
            raise serializers.ValidationError(
                'Birds cannot have hibernation records.'
            )
        
        # Проверка периода спячки
        if start and end and end < start:
            raise serializers.ValidationError(
                'end_hibernation must be greater than or equal to start_hibernation.'
            )

        return attrs


# ============================================================
# Organization

class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = [
            'id_org',
            'name_org',
            'address',
            'phone_org',
            'email_org',
        ]


# ============================================================
# Animal Purchase

class AnimalPurchaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalPurchase
        fields = [
            'animal',
            'seller',
            'cost_purchase',
            'purchase_date',
        ]


# ============================================================
# Animal Rental

class AnimalRentalSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnimalRental
        fields = [
            'id_rental',
            'animal',
            'direction',
            'partner',
            'start_rental',
            'end_rental',
            'cost_rental',
        ]
        read_only_fields = [
            'id_rental',
        ]

    def validate(self, attrs):
        start = effective_value(self, attrs, 'start_rental')
        end = effective_value(self, attrs, 'end_rental')

        if start and end and end < start:
            raise serializers.ValidationError(
                'end_rental must be greater than or equal to start_rental.'
            )

        return attrs

# ============================================================
# Authentication and account serializers

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from djoser import serializers as djoser_serializers


class StaffUserCreateSerializer(djoser_serializers.UserCreateSerializer):
    """Tài khoản tự đăng ký được đưa vào nhóm Staff; Admin phải được cấp riêng."""

    def create(self, validated_data):
        user = super().create(validated_data)
        staff_group, _ = Group.objects.get_or_create(name='Staff')
        user.groups.add(staff_group)
        return user


class CurrentUserSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'role')
        read_only_fields = ('id', 'username', 'role')

    def get_role(self, user):
        if user.is_superuser or user.groups.filter(name='Admin').exists():
            return 'Admin'
        if user.groups.filter(name='Staff').exists():
            return 'Staff'
        return 'Unassigned'


# ============================================================
# Admin user management

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

User = get_user_model()

class AdminUserSerializer(serializers.ModelSerializer):
    role = serializers.ChoiceField(choices=('Admin', 'Staff'), write_only=True, required=True)
    role_display = serializers.SerializerMethodField(read_only=True)
    password = serializers.CharField(write_only=True, required=False, min_length=8)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'is_active', 'date_joined', 'role', 'role_display', 'password')
        read_only_fields = ('id', 'date_joined')

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['role'] = self.get_role_display(instance)
        data.pop('role_display', None)
        return data

    def get_role_display(self, obj):
        if obj.is_superuser or obj.groups.filter(name='Admin').exists():
            return 'Admin'
        if obj.groups.filter(name='Staff').exists():
            return 'Staff'
        return 'Unassigned'

    def validate(self, attrs):
        if self.instance is None and not attrs.get('password'):
            raise serializers.ValidationError({'password': 'Это поле обязательно при создании пользователя.'})
        return attrs

    @staticmethod
    def set_role(user, role):
        staff_group, _ = Group.objects.get_or_create(name='Staff')
        admin_group, _ = Group.objects.get_or_create(name='Admin')
        user.groups.remove(staff_group, admin_group)
        user.groups.add(admin_group if role == 'Admin' else staff_group)

    def create(self, validated_data):
        password = validated_data.pop('password')
        role = validated_data.pop('role')
        username = validated_data.pop('username')
        user = User.objects.create_user(username=username, password=password, **validated_data)
        self.set_role(user, role)
        return user

    def update(self, instance, validated_data):
        role = validated_data.pop('role', None)
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        if role:
            self.set_role(instance, role)
        return instance


# ============================================================
# Zoo ystem Settings Serializer

class ZooSystemSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ZooSystemSettings
        fields = (
            'id', 'zoo_name', 'zoo_address', 'contact_email', 'contact_phone',
            'timezone', 'date_format', 'currency', 'updated_at',
        )
        read_only_fields = ('id', 'updated_at')
