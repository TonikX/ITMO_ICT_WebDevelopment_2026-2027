from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views
urlpatterns=[
 path('',views.rooms,name='rooms'),path('rooms/<int:pk>/',views.room_detail,name='room_detail'),
 path('register/',views.register,name='register'),path('login/',views.SiteLogin.as_view(),name='login'),path('logout/',LogoutView.as_view(),name='logout'),
 path('rooms/<int:pk>/book/',views.book,name='book'),path('rooms/<int:pk>/book/<int:booking_id>/edit/',views.book,name='edit_booking'),
 path('bookings/',views.my_bookings,name='my_bookings'),path('bookings/<int:pk>/delete/',views.cancel,name='cancel'),path('bookings/<int:pk>/review/',views.review,name='review'),
 path('staff/',views.dashboard,name='dashboard'),path('staff/bookings/<int:pk>/<str:target>/',views.change_status,name='change_status'),path('staff/guests/',views.guests,name='guests'),
 path('staff/rooms/',views.manage_rooms,name='manage_rooms'),path('staff/rooms/new/',views.edit_room,name='add_room'),path('staff/rooms/<int:pk>/edit/',views.edit_room,name='edit_room')]
