from django.contrib import admin
from .models import Club, User, Mountain, AscentStatus, Incident, Ascent, AscentParticipant
# username = anxi, email = anxi@mail.ru, password = 12345678

admin.site.register(Club)
admin.site.register(User)
admin.site.register(Mountain)
admin.site.register(AscentStatus)
admin.site.register(Incident)
admin.site.register(Ascent)
admin.site.register(AscentParticipant)
