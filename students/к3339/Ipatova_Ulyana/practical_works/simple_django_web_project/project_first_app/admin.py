from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin

from .models import Owner, Car, Ownership, DriverLicense


class OwnerInline(admin.StackedInline):
    model = Owner
    fields = ['birth_date', 'passport_number', 'address', 'nationality']
    extra = 0
    max_num = 1
    can_delete = False
    verbose_name = 'Профиль автовладельца'
    verbose_name_plural = 'Профиль автовладельца'


class OwnerUserAdmin(UserAdmin):
    inlines = [OwnerInline]


class OwnerAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'birth_date']
    fields = ['user', 'birth_date', 'passport_number', 'address', 'nationality']


User = get_user_model()
admin.site.unregister(User)
admin.site.register(User, OwnerUserAdmin)
admin.site.register(Owner, OwnerAdmin)
admin.site.register(Car)
admin.site.register(Ownership)
admin.site.register(DriverLicense)
