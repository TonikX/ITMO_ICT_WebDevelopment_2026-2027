from django.urls import path
from . import views

urlpatterns = [
    path("countries/", views.CountryListCreateView.as_view()),
    path("document-types/", views.DocumentTypeListCreateView.as_view()),
    path("cities/", views.CityListCreateView.as_view()),
    path("room-types/", views.RoomTypeListCreateView.as_view()),
    path("floors/", views.HotelFloorListCreateView.as_view()),
    path("rooms/", views.RoomListCreateView.as_view()),
    path("rooms/<int:pk>/", views.RoomDetailView.as_view()),
    path("clients/", views.ClientListCreateView.as_view()),
    path("clients/<int:pk>/", views.ClientDetailView.as_view()),
    path("stays/", views.StayListCreateView.as_view()),
    path("stays/<int:pk>/", views.StayDetailView.as_view()),
    path("employees/", views.EmployeeListCreateView.as_view()),
    path("employees/<int:pk>/", views.EmployeeDetailView.as_view()),
    path("schedules/", views.CleaningScheduleListCreateView.as_view()),
    path("schedules/<int:pk>/", views.CleaningScheduleDetailView.as_view()),
    path("employees/hire/", views.HireEmployeeView.as_view()),
    path("employees/<int:pk>/dismiss/", views.DismissEmployeeView.as_view()),
    path("stays/check-in/", views.CheckInClientView.as_view()),
    path("stays/<int:pk>/check-out/", views.CheckOutClientView.as_view()),
    path("queries/room-clients/<int:room_id>/", views.RoomClientsInPeriodView.as_view()),
    path("queries/clients-by-city/", views.ClientsByCityCountView.as_view()),
    path("queries/client-cleaner/<int:client_id>/", views.ClientRoomCleanerView.as_view(),),
    path("queries/free-rooms/", views.FreeRoomsCountView.as_view()),
    path("queries/overlapping-clients/<int:client_id>/", views.OverlappingClientsView.as_view()),
    path("reports/quarterly/", views.QuarterlyReportView.as_view())]