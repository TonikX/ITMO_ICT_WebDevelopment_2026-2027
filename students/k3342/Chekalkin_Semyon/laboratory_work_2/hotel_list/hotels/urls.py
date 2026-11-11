from django.urls import path
from . import views
from django.views.generic import TemplateView

app_name = 'hotels'

urlpatterns = [
    path('', TemplateView.as_view(template_name='hotels/home.html'), name='home'),
]