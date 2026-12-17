from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Review, Room, Booking, Hotel

class RegisterForm(UserCreationForm):
    email = forms.EmailField(label='Электронная почта', required=True)
    first_name = forms.CharField(label='Имя',max_length=150)
    last_name = forms.CharField(label='Фамилия',max_length=150)
    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ('username','first_name','last_name','email')

class BookingForm(forms.Form):
    arrival = forms.DateField(label='Заезд',widget=forms.DateInput(attrs={'type':'date'},format='%Y-%m-%d'),input_formats=['%Y-%m-%d'])
    departure = forms.DateField(label='Выезд',widget=forms.DateInput(attrs={'type':'date'},format='%Y-%m-%d'),input_formats=['%Y-%m-%d'])
    guests = forms.IntegerField(label='Гостей',min_value=1)
    def __init__(self,*args,room,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['guests']=forms.IntegerField(label='Гостей',min_value=1,max_value=room.capacity)
        for field in ('arrival','departure'): self.fields[field].widget.attrs['min']=timezone.localdate().isoformat()

    def clean(self):
        data=super().clean(); a,b=data.get('arrival'),data.get('departure')
        if a and a < timezone.localdate(): self.add_error('arrival','Дата заезда не может быть в прошлом.')
        if a and b and b<=a: self.add_error('departure','Дата выезда должна быть позже даты заезда.')
        return data

class ReviewForm(forms.ModelForm):
    class Meta:
        model=Review
        fields=['rating','text']
        widgets={'rating':forms.NumberInput(attrs={'min':1,'max':10}),'text':forms.Textarea(attrs={'rows':5})}

class RoomFilter(forms.Form):
    q=forms.CharField(label='Поиск',required=False)
    hotel=forms.ModelChoiceField(label='Отель',queryset=Hotel.objects.all(),required=False,empty_label='Все отели')
    room_type=forms.ChoiceField(label='Тип',choices=[('','Все типы'),*Room.Type.choices],required=False)
    capacity=forms.IntegerField(label='Гостей от',min_value=1,required=False)
    max_price=forms.DecimalField(label='Цена до, ₽',min_value=0,required=False)
    arrival=forms.DateField(label='Заезд',required=False,widget=forms.DateInput(attrs={'type':'date'},format='%Y-%m-%d'),input_formats=['%Y-%m-%d'])
    departure=forms.DateField(label='Выезд',required=False,widget=forms.DateInput(attrs={'type':'date'},format='%Y-%m-%d'),input_formats=['%Y-%m-%d'])
    sort=forms.ChoiceField(label='Сортировка',choices=[('','По отелю'),('price','Сначала дешевле'),('-price','Сначала дороже')],required=False)
    def clean(self):
        d=super().clean(); a,b=d.get('arrival'),d.get('departure')
        if bool(a)!=bool(b) or (a and b and b<=a): raise forms.ValidationError('Укажите обе даты; выезд должен быть позже заезда.')
        if a and a<timezone.localdate(): self.add_error('arrival','Дата заезда не может быть в прошлом.')
        return d

class RoomAdminForm(forms.ModelForm):
    class Meta:
        model=Room
        fields='__all__'

    def clean(self):
        data=super().clean()
        if self.instance.pk:
            bookings=self.instance.bookings.all()
            if data.get('hotel') and data['hotel'].pk != self.instance.hotel_id and bookings.exists():
                self.add_error('hotel','Нельзя переносить номер с историей бронирований в другой отель.')
            capacity=data.get('capacity')
            if capacity is not None and bookings.filter(status__in=[Booking.Status.RESERVED,Booking.Status.IN],guests__gt=capacity).exists():
                self.add_error('capacity','Вместимость меньше числа гостей в незавершённых бронированиях.')
        return data
