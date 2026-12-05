from django.contrib import admin
from .models import (
    Company,
    Decorator,
    Site,
    Zone,
    Species,
    Plant,
    Employee,
    CareAssignment,
    WateringRule,
)

admin.site.register(Company)
admin.site.register(Decorator)
admin.site.register(Site)
admin.site.register(Zone)
admin.site.register(Species)
admin.site.register(Plant)
admin.site.register(Employee)
admin.site.register(CareAssignment)
admin.site.register(WateringRule)
