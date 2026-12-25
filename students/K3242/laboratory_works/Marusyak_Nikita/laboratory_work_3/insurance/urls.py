from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('organizations', views.OrganizationViewSet)
router.register('persons', views.PersonViewSet)
router.register('risk-categories', views.RiskCategoryViewSet)
router.register('agents', views.AgentViewSet)
router.register('employment-contracts', views.EmploymentContractViewSet)
router.register('contracts', views.ContractViewSet)
router.register('rates', views.ContractRateViewSet)
router.register('members', views.ContractMemberViewSet)
router.register('cases', views.InsuranceCaseViewSet)

urlpatterns = [
    path('me/permissions/', views.CurrentPermissionsView.as_view()),
    path('analytics/organizations/<int:pk>/related/', views.RelatedOrganizationsView.as_view()),
    path('analytics/agents/contracts/', views.AgentCountsView.as_view()),
    path('analytics/persons/<int:pk>/colleagues/', views.ColleaguesView.as_view()),
    path('analytics/case-payouts/', views.CasePayoutsView.as_view()),
    path('analytics/organization-contracts/', views.OrganizationContractsView.as_view()),
    path('reports/company/', views.CompanyReportView.as_view()),
    path('', include(router.urls)),
]
