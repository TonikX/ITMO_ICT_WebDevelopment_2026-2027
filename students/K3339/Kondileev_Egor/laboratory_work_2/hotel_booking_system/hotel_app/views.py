from datetime import timedelta
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q, Avg
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import Hotel, Room, Booking, Review
from .forms import RegisterForm, BookingForm, ReviewForm, RoomFilter, RoomAdminForm
from .services import reserve, delete_reservation, transition, unavailable_bookings

def page(request, qs, per=6):
    p=Paginator(qs,per).get_page(request.GET.get('page'))
    params=request.GET.copy(); params.pop('page',None)
    return {'page':p,'query':params.urlencode(),'pages':p.paginator.get_elided_page_range(p.number,on_each_side=1,on_ends=1)}

def display(request, template, **ctx):
    return render(request,template+'.html',ctx,using='jinja2')

def staff(request):
    if not request.user.is_authenticated or not request.user.is_staff: raise PermissionDenied

def rooms(request):
    qs=Room.objects.filter(active=True).select_related('hotel','hotel__owner').prefetch_related('amenities').annotate(avg_rating=Avg('reviews__rating')).order_by('hotel__name','number','pk')
    form=RoomFilter(request.GET or None)
    if form.is_valid():
        d=form.cleaned_data
        if d['q']:
            q=d['q']; qs=qs.filter(Q(hotel__name__icontains=q)|Q(hotel__address__icontains=q)|Q(number__icontains=q)|Q(description__icontains=q)|Q(pk__in=Room.objects.filter(amenities__name__icontains=q).values('pk'))).distinct()
        for field in ('hotel','room_type'):
            if d[field]: qs=qs.filter(**{field:d[field]})
        if d['capacity']: qs=qs.filter(capacity__gte=d['capacity'])
        if d['max_price'] is not None: qs=qs.filter(price__lte=d['max_price'])
        if d['arrival'] and d['departure']:
            busy=unavailable_bookings(d['arrival'],d['departure']).values('room_id')
            qs=qs.exclude(pk__in=busy)
        if d['sort']: qs=qs.order_by(d['sort'],'pk')
    elif form.is_bound:
        qs=qs.none()
    return display(request,'rooms',form=form,hotel_count=Hotel.objects.count(),**page(request,qs))

def room_detail(request,pk):
    room=get_object_or_404(Room.objects.select_related('hotel','hotel__owner').prefetch_related('amenities'),pk=pk)
    if not room.active and not request.user.is_staff:
        if not request.user.is_authenticated or not room.bookings.filter(user=request.user).exists():
            raise PermissionDenied
    eligible=Booking.objects.filter(user=request.user,room=room,status=Booking.Status.OUT,review__isnull=True) if request.user.is_authenticated else []
    reviews=room.reviews.select_related('author')
    review_q=request.GET.get('q','').strip(); rating=request.GET.get('rating','')
    if review_q: reviews=reviews.filter(Q(text__icontains=review_q)|Q(author__username__icontains=review_q)|Q(author__first_name__icontains=review_q)|Q(author__last_name__icontains=review_q))
    if rating in {str(n) for n in range(1,11)}: reviews=reviews.filter(rating=int(rating))
    return display(request,'room_detail',room=room,eligible=eligible,avg=room.reviews.aggregate(a=Avg('rating'))['a'],review_q=review_q,rating=rating,ratings=range(1,11),**page(request,reviews,5))

def register(request):
    if request.user.is_authenticated: return redirect('rooms')
    form=RegisterForm(request.POST if request.method == 'POST' else None)
    if request.method=='POST' and form.is_valid():
        user=form.save(); login(request,user); messages.success(request,'Аккаунт создан. Добро пожаловать!'); return redirect('rooms')
    return display(request,'form',form=form,title='Регистрация',submit='Создать аккаунт')

class SiteLogin(LoginView):
    template_name='login.html'
    def render_to_response(self,context,**kwargs):
        return render(self.request,self.template_name,context,using='jinja2')

@login_required
def book(request,pk,booking_id=None):
    b=get_object_or_404(Booking,pk=booking_id,user=request.user,room_id=pk) if booking_id else None
    if b and not b.editable: raise PermissionDenied
    room=get_object_or_404(Room,pk=pk) if b else get_object_or_404(Room,pk=pk,active=True)
    initial={'arrival':b.arrival,'departure':b.departure,'guests':b.guests} if b else {'arrival':timezone.localdate(),'departure':timezone.localdate()+timedelta(days=1),'guests':1}
    form=BookingForm(request.POST if request.method == 'POST' else None,room=room,initial=initial)
    if request.method=='POST' and form.is_valid():
        try: reserve(request.user,room,form.cleaned_data,booking_id)
        except ValidationError as e: form.add_error(None,'; '.join(e.messages))
        except Booking.DoesNotExist: raise PermissionDenied
        except Room.DoesNotExist: form.add_error(None,'Номер больше не существует.')
        else: messages.success(request,'Бронирование сохранено.'); return redirect('my_bookings')
    return display(request,'form',form=form,title='Изменить бронь' if b else 'Забронировать номер',subtitle=f'{room} · {b.nightly_price if b else room.price} ₽ / ночь',submit='Сохранить',room=room)

@login_required
def my_bookings(request):
    qs=Booking.objects.filter(user=request.user).select_related('room__hotel')
    status=request.GET.get('status',''); q=request.GET.get('q','').strip()
    if status in Booking.Status.values: qs=qs.filter(status=status)
    if q: qs=qs.filter(Q(room__hotel__name__icontains=q)|Q(room__number__icontains=q))
    return display(request,'bookings',statuses=Booking.Status.choices,status=status,q=q,**page(request,qs))

@login_required
@require_POST
def cancel(request,pk):
    get_object_or_404(Booking,pk=pk,user=request.user)
    try: delete_reservation(request.user,pk)
    except ValidationError as e: messages.error(request,'; '.join(e.messages))
    except Booking.DoesNotExist: messages.error(request,'Бронь уже удалена.')
    else: messages.success(request,'Бронирование удалено.')
    return redirect('my_bookings')

@login_required
def review(request,pk):
    b=get_object_or_404(Booking.objects.select_related('room'),pk=pk,user=request.user,status=Booking.Status.OUT)
    if Review.objects.filter(booking=b).exists(): messages.info(request,'Отзыв уже оставлен.'); return redirect('room_detail',pk=b.room_id)
    form=ReviewForm(request.POST if request.method == 'POST' else None)
    if request.method=='POST' and form.is_valid():
        try:
            with transaction.atomic():
                b=Booking.objects.select_for_update().get(pk=pk,user=request.user,status=Booking.Status.OUT)
                if Review.objects.filter(booking=b).exists(): raise ValidationError('Отзыв уже оставлен.')
                r=form.save(commit=False); r.booking=b; r.author=request.user; r.room=b.room
                r.arrival=timezone.localtime(b.checked_in).date(); r.departure=timezone.localtime(b.checked_out).date(); r.full_clean(); r.save()
        except (ValidationError,IntegrityError): form.add_error(None,'Не удалось сохранить отзыв. Возможно, он уже существует.')
        else: messages.success(request,'Спасибо за отзыв!'); return redirect('room_detail',pk=b.room_id)
    return display(request,'form',form=form,title='Оставить отзыв',subtitle=str(b.room),submit='Опубликовать')

def dashboard(request):
    staff(request)
    qs=Booking.objects.select_related('user','room__hotel'); q=request.GET.get('q','').strip(); status=request.GET.get('status','')
    if q: qs=qs.filter(Q(user__username__icontains=q)|Q(user__first_name__icontains=q)|Q(user__last_name__icontains=q)|Q(room__hotel__name__icontains=q)|Q(room__number__icontains=q))
    if status in Booking.Status.values: qs=qs.filter(status=status)
    return display(request,'dashboard',statuses=Booking.Status.choices,status=status,q=q,reserved=Booking.objects.filter(status='reserved').count(),occupied=Booking.objects.filter(status='in').count(),completed=Booking.objects.filter(status='out').count(),**page(request,qs,10))

@require_POST
def change_status(request,pk,target):
    staff(request); get_object_or_404(Booking,pk=pk)
    try: transition(pk,target)
    except ValidationError as e: messages.error(request,'; '.join(e.messages))
    except Booking.DoesNotExist: messages.error(request,'Бронь удалена.')
    else: messages.success(request,'Статус проживания изменен.')
    return redirect('dashboard')

def guests(request):
    staff(request)
    now=timezone.now(); start=now-timedelta(days=30)
    qs=Booking.objects.filter(checked_in__isnull=False,checked_in__lte=now).filter(Q(checked_out__isnull=True)|Q(checked_out__gte=start)).select_related('user','room__hotel').order_by('-checked_in','-pk')
    q=request.GET.get('q','').strip(); hotel=request.GET.get('hotel','')
    if q: qs=qs.filter(Q(user__username__icontains=q)|Q(user__first_name__icontains=q)|Q(user__last_name__icontains=q)|Q(room__number__icontains=q))
    if hotel.isdecimal() and len(hotel)<=18: qs=qs.filter(room__hotel_id=int(hotel))
    return display(request,'guests',start=timezone.localtime(start),end=timezone.localtime(now),q=q,hotel=hotel,hotels=Hotel.objects.all(),**page(request,qs,10))

def manage_rooms(request):
    staff(request)
    q=request.GET.get('q','').strip(); hotel=request.GET.get('hotel','')
    room_type=request.GET.get('room_type',''); active=request.GET.get('active','')
    qs=Room.objects.select_related('hotel')
    if q: qs=qs.filter(Q(hotel__name__icontains=q)|Q(number__icontains=q))
    if hotel.isdecimal() and len(hotel)<=18: qs=qs.filter(hotel_id=int(hotel))
    if room_type in Room.Type.values: qs=qs.filter(room_type=room_type)
    if active in ('yes','no'): qs=qs.filter(active=active=='yes')
    return display(request,'manage_rooms',q=q,hotel=hotel,hotels=Hotel.objects.all(),room_type=room_type,room_types=Room.Type.choices,active=active,**page(request,qs,10))

@transaction.atomic
def edit_room(request,pk=None):
    staff(request)
    rooms=Room.objects.select_for_update() if request.method=='POST' else Room.objects.all()
    room=get_object_or_404(rooms,pk=pk) if pk else None
    form=RoomAdminForm(request.POST if request.method == 'POST' else None,instance=room)
    if request.method=='POST' and form.is_valid():
        form.save(); messages.success(request,'Номер сохранен.'); return redirect('manage_rooms')
    return display(request,'form',form=form,title='Редактировать номер' if room else 'Добавить номер',submit='Сохранить')
