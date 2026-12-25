from django.db.models import Q
from django.db.models.deletion import ProtectedError, RestrictedError
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from . import analytics
from .models import Organization, Person, RiskCategory, Agent, EmploymentContract, InsuranceContract, ContractRate, ContractMember, InsuranceCase
from .serializers import (
    OrganizationSerializer, PersonSerializer, RiskCategorySerializer, AgentSerializer,
    EmploymentContractSerializer, ContractSerializer, ContractRateSerializer, ContractMemberSerializer,
    InsuranceCaseSerializer, AgentContractsSerializer, ContractEmployeesSerializer, PeriodSerializer, DateSerializer,
)


class DirectorOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and (request.method in permissions.SAFE_METHODS or request.user.is_staff))


class CRUDViewSet(viewsets.ModelViewSet):
    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except (ProtectedError, RestrictedError):
            return Response({'detail': 'Запись связана с другими объектами.'}, status=status.HTTP_409_CONFLICT)


class OrganizationViewSet(CRUDViewSet):
    queryset = Organization.objects.order_by('id')
    serializer_class = OrganizationSerializer


class PersonViewSet(CRUDViewSet):
    queryset = Person.objects.order_by('id')
    serializer_class = PersonSerializer


class RiskCategoryViewSet(CRUDViewSet):
    queryset = RiskCategory.objects.order_by('id')
    serializer_class = RiskCategorySerializer


class AgentViewSet(CRUDViewSet):
    queryset = Agent.objects.order_by('id')
    serializer_class = AgentSerializer
    permission_classes = [DirectorOrReadOnly]

    @action(detail=True, methods=['get'], url_path='contracts', serializer_class=AgentContractsSerializer)
    def contracts(self, request, pk=None):
        agent = self.get_object()
        return Response(self.get_serializer(agent).data)

    @action(detail=True, methods=['post'], serializer_class=EmploymentContractSerializer)
    def hire(self, request, pk=None):
        agent = self.get_object()
        data = request.data.copy()
        data['agent'] = agent.pk
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'], serializer_class=DateSerializer)
    def fire(self, request, pk=None):
        agent = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        day = serializer.validated_data.get('date', timezone.localdate())
        employment = agent.employment_contracts.filter(start_date__lte=day).filter(Q(end_date__isnull=True) | Q(end_date__gte=day)).order_by('-start_date').first()
        if employment is None:
            raise ValidationError('На указанную дату нет действующего трудового договора.')
        update = EmploymentContractSerializer(employment, data={'end_date': day}, partial=True)
        update.is_valid(raise_exception=True)
        update.save()
        return Response(update.data)


class EmploymentContractViewSet(CRUDViewSet):
    queryset = EmploymentContract.objects.order_by('id')
    serializer_class = EmploymentContractSerializer
    permission_classes = [DirectorOrReadOnly]


class ContractViewSet(CRUDViewSet):
    queryset = InsuranceContract.objects.order_by('id').prefetch_related('employees')
    serializer_class = ContractSerializer

    @action(detail=True, methods=['get'], url_path='employees', serializer_class=ContractEmployeesSerializer)
    def employees(self, request, pk=None):
        contract = self.get_object()
        return Response(self.get_serializer(contract).data)


class ContractRateViewSet(CRUDViewSet):
    queryset = ContractRate.objects.order_by('id')
    serializer_class = ContractRateSerializer


class ContractMemberViewSet(CRUDViewSet):
    queryset = ContractMember.objects.order_by('id')
    serializer_class = ContractMemberSerializer

    def destroy(self, request, *args, **kwargs):
        member = self.get_object()
        if member.contract.cases.filter(person=member.person).exists():
            return Response({'detail': 'Для сотрудника зарегистрирован страховой случай.'}, status=status.HTTP_409_CONFLICT)
        return super().destroy(request, *args, **kwargs)


class InsuranceCaseViewSet(CRUDViewSet):
    queryset = InsuranceCase.objects.order_by('id')
    serializer_class = InsuranceCaseSerializer


def get_date(request):
    serializer = DateSerializer(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data.get('date', timezone.localdate())


def get_period(request):
    serializer = PeriodSerializer(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data['date_from'], serializer.validated_data['date_to']


class RelatedOrganizationsView(APIView):
    def get(self, request, pk):
        org = get_object_or_404(Organization, pk=pk)
        data = analytics.related_organizations(org, get_date(request))
        return Response(OrganizationSerializer(data, many=True).data)


class AgentCountsView(APIView):
    def get(self, request):
        return Response(analytics.agent_counts(*get_period(request)))


class ColleaguesView(APIView):
    def get(self, request, pk):
        person = get_object_or_404(Person, pk=pk)
        return Response(analytics.colleagues(person, get_date(request)))


class CasePayoutsView(APIView):
    def get(self, request):
        return Response(analytics.case_payouts(*get_period(request)))


class OrganizationContractsView(APIView):
    def get(self, request):
        return Response(analytics.organization_contracts())


class CompanyReportView(APIView):
    def get(self, request):
        return Response(analytics.company_report(get_date(request)))


class CurrentPermissionsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response({
            'is_staff': request.user.is_staff
        })
