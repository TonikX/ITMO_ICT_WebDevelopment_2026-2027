from decimal import Decimal
from django.db.models import Count, Exists, OuterRef, Q, Sum
from .models import Agent, EmploymentContract, InsuranceContract, InsuranceCase, Organization
from .serializers import OrganizationSerializer, MemberNestedSerializer, RateNestedSerializer

ZERO = Decimal('0.00')
KINDS = (InsuranceContract.INDIVIDUAL, InsuranceContract.COLLECTIVE)


def money(value):
    return format(value if value is not None else ZERO, '.2f')


def active_contracts(day):
    return InsuranceContract.objects.filter(signed_at__lte=day, start_date__lte=day, end_date__gte=day)


def related_organizations(organization, day):
    active = active_contracts(day).filter(contract_type=InsuranceContract.COLLECTIVE)
    agent_ids = active.filter(organization=organization).values('agent_id')
    org_ids = active.filter(agent_id__in=agent_ids).exclude(organization=organization).values('organization_id')
    return Organization.objects.filter(pk__in=org_ids).order_by('id')


def agent_counts(date_from, date_to):
    in_period = Q(contracts__signed_at__range=(date_from, date_to))
    agents = Agent.objects.annotate(
        individual_count=Count('contracts', filter=in_period & Q(contracts__contract_type=InsuranceContract.INDIVIDUAL)),
        collective_count=Count('contracts', filter=in_period & Q(contracts__contract_type=InsuranceContract.COLLECTIVE)),
    ).order_by('id')
    return [dict(agent_id=a.pk, full_name=a.full_name, individual_count=a.individual_count,
                 collective_count=a.collective_count, total_count=a.individual_count + a.collective_count) for a in agents]


def colleagues(person, day):
    contracts = active_contracts(day).filter(contract_type=InsuranceContract.COLLECTIVE, employees=person).select_related('organization').prefetch_related('members__person', 'members__rate__category').order_by('id')
    return [dict(contract_id=c.pk, number=c.number, organization=OrganizationSerializer(c.organization).data,
                 employees=MemberNestedSerializer(c.members.all(), many=True).data) for c in contracts]


def case_payouts(date_from, date_to):
    rows = InsuranceCase.objects.filter(decision=InsuranceCase.APPROVED, event_date__range=(date_from, date_to)).order_by().values('contract__contract_type').annotate(total=Sum('payout'))
    sums = {r['contract__contract_type']: r['total'] for r in rows}
    return {kind: money(sums.get(kind, ZERO)) for kind in KINDS}


def organization_contracts():
    result = []
    organizations = Organization.objects.order_by('id')
    for org in organizations:
        contracts = org.contracts.filter(contract_type=InsuranceContract.COLLECTIVE).order_by('id')
        details = []
        org_category_total = ZERO
        org_insured_total = ZERO
        org_paid_total = ZERO
        for contract in contracts:
            rates = contract.rates.select_related('category').annotate(employee_count=Count('members')).order_by('id')
            categories = []
            category_total = ZERO
            insured_total = ZERO
            for rate in rates:
                subtotal = rate.insured_sum * rate.employee_count
                category_total += rate.insured_sum
                insured_total += subtotal
                categories.append(dict(RateNestedSerializer(rate).data, employee_count=rate.employee_count, total_insured_sum=money(subtotal)))
            paid = contract.cases.filter(decision=InsuranceCase.APPROVED).aggregate(total=Sum('payout'))['total'] or ZERO
            org_category_total += category_total
            org_insured_total += insured_total
            org_paid_total += paid
            details.append(dict(contract_id=contract.pk, number=contract.number, agent_id=contract.agent_id,
                                signed_at=contract.signed_at.isoformat(), start_date=contract.start_date.isoformat(),
                                end_date=contract.end_date.isoformat(), categories=categories,
                                category_sum=money(category_total), total_insured_sum=money(insured_total), total_payout=money(paid)))
        result.append(dict(organization=OrganizationSerializer(org).data, contracts=details,
                           category_sum=money(org_category_total), total_insured_sum=money(org_insured_total), total_payout=money(org_paid_total)))
    return result


def empty_totals():
    return {kind: {'count': 0, 'insured_sum': ZERO} for kind in KINDS}


def add_contract(totals, kind, amount):
    totals[kind]['count'] += 1
    totals[kind]['insured_sum'] += amount


def format_totals(totals):
    return dict({kind: {'count': row['count'], 'insured_sum': money(row['insured_sum'])} for kind, row in totals.items()},
                total_count=sum(row['count'] for row in totals.values()),
                total_insured_sum=money(sum((row['insured_sum'] for row in totals.values()), ZERO)))


def company_report(day):
    employment = EmploymentContract.objects.filter(agent_id=OuterRef('pk'), start_date__lte=day).filter(Q(end_date__isnull=True) | Q(end_date__gte=day))
    working = list(Agent.objects.annotate(working=Exists(employment)).filter(working=True).order_by('id'))
    per_agent = {agent.pk: empty_totals() for agent in working}
    all_totals = empty_totals()
    working_totals = empty_totals()
    policies = active_contracts(day).annotate(collective_sum=Sum('members__rate__insured_sum'))
    for contract in policies:
        amount = contract.individual_sum if contract.contract_type == InsuranceContract.INDIVIDUAL else contract.collective_sum or ZERO
        add_contract(all_totals, contract.contract_type, amount)
        if contract.agent_id in per_agent:
            add_contract(per_agent[contract.agent_id], contract.contract_type, amount)
            add_contract(working_totals, contract.contract_type, amount)
    return dict(date=day.isoformat(),
                agents=[dict(agent_id=a.pk, full_name=a.full_name, **format_totals(per_agent[a.pk])) for a in working],
                working_agents_total=format_totals(working_totals), company_total=format_totals(all_totals))
