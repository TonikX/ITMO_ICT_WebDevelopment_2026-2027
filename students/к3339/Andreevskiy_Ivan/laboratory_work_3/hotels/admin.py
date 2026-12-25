from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet

from .models import CleaningSchedule, Employee, Floor, Guest, Room, RoomType, Stay, StayGuest
from .transactions import hotel_transaction


class OccupantsFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return
        members = [form for form in self.forms if form.cleaned_data and not form.cleaned_data.get("DELETE")]
        if not members:
            raise ValidationError("Укажите хотя бы одного гостя.")
        if self.instance.room_id and len(members) > self.instance.room.room_type.capacity:
            raise ValidationError("Превышена вместимость номера.")


class OccupantInline(admin.TabularInline):
    model = StayGuest
    formset = OccupantsFormSet
    extra = 1
    min_num = 1


@admin.register(Stay)
class StayAdmin(admin.ModelAdmin):
    list_display = ["id", "room", "check_in", "check_out", "daily_rate"]
    list_filter = ["room__floor", "check_in"]
    inlines = [OccupantInline]

    @hotel_transaction
    def changeform_view(self, *args, **kwargs):
        return super().changeform_view(*args, **kwargs)


@admin.register(Guest)
class GuestAdmin(admin.ModelAdmin):
    list_display = ["last_name", "first_name", "passport_number"]
    search_fields = ["last_name", "first_name", "passport_number"]


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ["last_name", "first_name", "hired_on", "dismissed_on"]


for model in (Floor, RoomType, Room, CleaningSchedule):
    admin.site.register(model)
admin.site.site_header = "Администратор гостиницы"
admin.site.site_title = "Hotel Management"
