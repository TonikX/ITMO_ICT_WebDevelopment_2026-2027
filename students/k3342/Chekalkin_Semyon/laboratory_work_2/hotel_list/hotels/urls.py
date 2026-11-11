from django.urls import path
from . import views
from django.views.generic import TemplateView
from .views import HotelListView, HotelDetailView

app_name = 'hotels'

urlpatterns = [
    path('', TemplateView.as_view(template_name='hotels/home.html'), name='home'),
    path('hotels/', HotelListView.as_view(), name='hotel_list'),
    path('hotels/<int:pk>/', HotelDetailView.as_view(), name='hotel_detail'),
]