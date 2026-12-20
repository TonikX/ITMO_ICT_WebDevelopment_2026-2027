from django.contrib import admin

from .models import Booking, Building, Feature, Room


admin.site.register(Building)
admin.site.register(Feature)


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "building", "capacity"]
    list_filter = ["building", "features"]
    search_fields = ["code", "name"]
    filter_horizontal = ["features"]


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ["room", "owner", "day", "slot", "status"]
    list_filter = ["status", "room__building", "day"]
    readonly_fields = ["room", "owner", "day", "slot", "purpose", "created_at"]

    def has_add_permission(self, request):
        return False

    def get_queryset(self, request):
        entries = super().get_queryset(request)
        if request.method == "POST" and getattr(request.resolver_match, "url_name", "") == "rooms_booking_change":
            return entries.select_for_update()
        return entries

    def get_readonly_fields(self, request, obj=None):
        if obj is not None and obj.status != Booking.Status.PENDING:
            return [*self.readonly_fields, "status"]
        return self.readonly_fields

    def save_model(self, request, obj, form, change):
        if "status" in form.changed_data:
            obj.save(update_fields=["status"])
