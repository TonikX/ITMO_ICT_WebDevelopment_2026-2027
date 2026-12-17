from django.contrib import admin, messages
from django.core.exceptions import ValidationError
from .models import Hotel, Room, Amenity, Booking, Review
from .services import transition
from .forms import RoomAdminForm

@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display=('name','owner','address'); search_fields=('name','address','owner__username')

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    form=RoomAdminForm
    list_display=('number','hotel','room_type','price','capacity','active'); list_filter=('hotel','room_type','active'); search_fields=('number','hotel__name'); filter_horizontal=('amenities',)

admin.site.register(Amenity)

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display=('id','user','room','arrival','departure','status','checked_in','checked_out'); list_filter=('status','room__hotel'); search_fields=('user__username','user__first_name','user__last_name','room__number'); actions=('check_in','check_out')
    readonly_fields=('user','room','arrival','departure','guests','nightly_price','status','checked_in','checked_out','created')
    def has_add_permission(self,request): return False
    def has_delete_permission(self,request,obj=None): return False
    def _transition(self,request,qs,target):
        ok=0
        for pk in qs.values_list('pk',flat=True):
            try: transition(pk,target); ok+=1
            except Booking.DoesNotExist: self.message_user(request,f'#{pk}: бронь уже удалена.',messages.ERROR)
            except ValidationError as e: self.message_user(request,f'#{pk}: {"; ".join(e.messages)}',messages.ERROR)
        self.message_user(request,f'Обработано: {ok}',messages.SUCCESS)
    @admin.action(permissions=['change'], description='Заселить выбранных гостей')
    def check_in(self,request,queryset): self._transition(request,queryset,Booking.Status.IN)
    @admin.action(permissions=['change'], description='Выселить выбранных гостей')
    def check_out(self,request,queryset): self._transition(request,queryset,Booking.Status.OUT)

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display=('author','room','rating','arrival','departure'); list_filter=('rating','room__hotel'); search_fields=('author__username','text')
    readonly_fields=('booking','author','room','arrival','departure','text','rating','created')
    def has_add_permission(self,request): return False

admin.site.site_header='Управление отелями'
admin.site.site_title='Управление отелями'
