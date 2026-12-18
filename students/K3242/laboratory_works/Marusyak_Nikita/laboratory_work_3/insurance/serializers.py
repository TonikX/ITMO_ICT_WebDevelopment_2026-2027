from decimal import Decimal
from django.db.models import Q
from rest_framework import serializers
from .models import (
    Organization, Person, RiskCategory, Agent, EmploymentContract,
    InsuranceContract, ContractRate, ContractMember, InsuranceCase,
)


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = '__all__'


class PersonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Person
        fields = '__all__'


class RiskCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = RiskCategory
        fields = '__all__'


class AgentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Agent
        fields = '__all__'


class EmploymentContractSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmploymentContract
        fields = '__all__'

    def validate(self, attrs):
        data = merged(self.instance, attrs, ['agent', 'signed_at', 'start_date', 'end_date'])
        agent, signed, start, end = (data[k] for k in ('agent', 'signed_at', 'start_date', 'end_date'))
        if signed > start or (end and end < start):
            raise serializers.ValidationError('Некорректные даты трудового договора.')
        if self.instance and agent != self.instance.agent:
            raise serializers.ValidationError({'agent': 'Нельзя менять агента трудового договора.'})
        overlaps = EmploymentContract.objects.filter(agent=agent).filter(Q(end_date__isnull=True) | Q(end_date__gte=start))
        if end:
            overlaps = overlaps.filter(start_date__lte=end)
        if self.instance:
            overlaps = overlaps.exclude(pk=self.instance.pk)
        if overlaps.exists():
            raise serializers.ValidationError('Периоды трудовых договоров агента не должны пересекаться.')
        return attrs


def merged(instance, attrs, fields):
    return {name: attrs.get(name, getattr(instance, name, None)) for name in fields}


class ContractSerializer(serializers.ModelSerializer):
    class Meta:
        model = InsuranceContract
        fields = '__all__'
        read_only_fields = ('employees',)

    def validate(self, attrs):
        data = merged(self.instance, attrs, ['contract_type', 'organization', 'person', 'individual_sum', 'signed_at', 'start_date', 'end_date'])
        kind = data['contract_type']
        if kind == InsuranceContract.INDIVIDUAL:
            if not data['person'] or data['organization'] or data['individual_sum'] is None:
                raise serializers.ValidationError('Для индивидуального договора нужны person и individual_sum; organization должна быть null.')
        elif kind == InsuranceContract.COLLECTIVE:
            if not data['organization'] or data['person'] or data['individual_sum'] is not None:
                raise serializers.ValidationError('Для коллективного договора нужна organization; person и individual_sum должны быть null.')
        if data['signed_at'] > data['start_date'] or data['start_date'] > data['end_date']:
            raise serializers.ValidationError('Дата заключения <= начало <= конец действия договора.')
        if self.instance:
            for field in ('contract_type', 'organization', 'person'):
                if data[field] != getattr(self.instance, field):
                    raise serializers.ValidationError({field: 'Тип и страхователь уже заключенного договора не изменяются.'})
            if self.instance.cases.filter(Q(event_date__lt=data['start_date']) | Q(event_date__gt=data['end_date'])).exists():
                raise serializers.ValidationError('Новый срок исключает существующий страховой случай.')
            if kind == InsuranceContract.INDIVIDUAL and self.instance.cases.filter(payout__gt=data['individual_sum']).exists():
                raise serializers.ValidationError('Страховая сумма ниже уже зарегистрированной выплаты.')
        return attrs


class ContractRateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContractRate
        fields = '__all__'
        validators = [serializers.UniqueTogetherValidator(queryset=ContractRate.objects.all(), fields=('contract', 'category'))]

    def validate(self, attrs):
        data = merged(self.instance, attrs, ['contract', 'category', 'insured_sum'])
        if data['contract'].contract_type != InsuranceContract.COLLECTIVE:
            raise serializers.ValidationError({'contract': 'Категории задаются только для коллективного договора.'})
        if self.instance:
            if data['contract'] != self.instance.contract or data['category'] != self.instance.category:
                raise serializers.ValidationError('Договор и категория тарифа не изменяются.')
            people = self.instance.members.values_list('person_id', flat=True)
            if InsuranceCase.objects.filter(contract=self.instance.contract, person_id__in=people, payout__gt=data['insured_sum']).exists():
                raise serializers.ValidationError('Страховая сумма ниже уже зарегистрированной выплаты.')
        return attrs


class ContractMemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContractMember
        fields = '__all__'
        validators = [serializers.UniqueTogetherValidator(queryset=ContractMember.objects.all(), fields=('contract', 'person'))]

    def validate(self, attrs):
        data = merged(self.instance, attrs, ['contract', 'person', 'rate'])
        contract, person, rate = data['contract'], data['person'], data['rate']
        if contract.contract_type != InsuranceContract.COLLECTIVE or rate.contract_id != contract.pk:
            raise serializers.ValidationError('Сотрудник и тариф должны принадлежать одному коллективному договору.')
        if self.instance:
            if contract != self.instance.contract or person != self.instance.person:
                raise serializers.ValidationError('Договор и сотрудник записи не изменяются.')
            if contract.cases.filter(person=person, payout__gt=rate.insured_sum).exists():
                raise serializers.ValidationError('Новая категория имеет страховую сумму ниже существующей выплаты.')
        return attrs


class InsuranceCaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = InsuranceCase
        fields = '__all__'

    def validate(self, attrs):
        data = merged(self.instance, attrs, ['contract', 'person', 'event_date', 'decision', 'payout'])
        contract, person, event_date = data['contract'], data['person'], data['event_date']
        decision = data['decision'] or InsuranceCase.PENDING
        payout = data['payout'] if data['payout'] is not None else Decimal('0.00')
        if not contract.start_date <= event_date <= contract.end_date:
            raise serializers.ValidationError({'event_date': 'Случай должен произойти в период действия договора.'})
        if contract.contract_type == InsuranceContract.INDIVIDUAL:
            if person.pk != contract.person_id:
                raise serializers.ValidationError({'person': 'Лицо не застраховано по этому договору.'})
            limit = contract.individual_sum
        else:
            member = contract.members.filter(person=person).select_related('rate').first()
            if member is None:
                raise serializers.ValidationError({'person': 'Лицо не входит в коллективный договор.'})
            limit = member.rate.insured_sum
        if decision == InsuranceCase.APPROVED and not Decimal('0.00') < payout <= limit:
            raise serializers.ValidationError({'payout': 'Одобренная выплата должна быть положительной и не превышать страховую сумму.'})
        if decision != InsuranceCase.APPROVED and payout != 0:
            raise serializers.ValidationError({'payout': 'При отказе или рассмотрении выплата должна быть нулевой.'})
        return attrs


class RateNestedSerializer(serializers.ModelSerializer):
    category = RiskCategorySerializer(read_only=True)

    class Meta:
        model = ContractRate
        fields = ('id', 'category', 'insured_sum')


class MemberNestedSerializer(serializers.ModelSerializer):
    person = PersonSerializer(read_only=True)
    rate = RateNestedSerializer(read_only=True)

    class Meta:
        model = ContractMember
        fields = ('id', 'person', 'rate')


class ContractEmployeesSerializer(serializers.ModelSerializer):
    employees = PersonSerializer(many=True, read_only=True)
    members = MemberNestedSerializer(many=True, read_only=True)
    rates = RateNestedSerializer(many=True, read_only=True)

    class Meta:
        model = InsuranceContract
        fields = ('id', 'number', 'contract_type', 'employees', 'members', 'rates')


class AgentContractsSerializer(serializers.ModelSerializer):
    contracts = ContractSerializer(many=True, read_only=True)

    class Meta:
        model = Agent
        fields = ('id', 'full_name', 'contracts')


class PeriodSerializer(serializers.Serializer):
    date_from = serializers.DateField()
    date_to = serializers.DateField()

    def validate(self, attrs):
        if attrs['date_from'] > attrs['date_to']:
            raise serializers.ValidationError('date_from не может быть позже date_to.')
        return attrs


class DateSerializer(serializers.Serializer):
    date = serializers.DateField(required=False)
