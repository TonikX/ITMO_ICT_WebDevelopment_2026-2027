from datetime import date, timedelta
from decimal import Decimal

from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import CleaningSchedule, Client, Floor, Room, Stay
from .serializers import ClientSerializer, EmployeeSerializer


# ---------- Вспомогательные функции ----------

def parse_date(value, name):
    """Разбор даты из параметра запроса (формат ГГГГ-ММ-ДД)"""
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValidationError({name: 'Укажите дату в формате ГГГГ-ММ-ДД.'})


def parse_int(value, name):
    try:
        return int(value)
    except (TypeError, ValueError):
        raise ValidationError({name: 'Укажите целое число.'})


def stays_overlapping(start, end, qs=None):
    """Проживания, которые пересекаются с периодом [start, end].
    Если check_out пустой, клиент ещё живёт в номере."""
    from django.db.models import Q
    qs = Stay.objects.all() if qs is None else qs
    qs = qs.filter(Q(check_out__isnull=True) | Q(check_out__gte=start))
    return qs.filter(check_in__lte=end)


# ---------- Запрос 1: клиенты, жившие в номере в период ----------

class RoomClientsView(APIView):
    """GET /api/analytics/room-clients/?room=101&start=2026-07-01&end=2026-07-31"""

    def get(self, request):
        number = request.query_params.get('room')
        if not number:
            raise ValidationError({'room': 'Укажите номер комнаты.'})
        start = parse_date(request.query_params.get('start'), 'start')
        end = parse_date(request.query_params.get('end'), 'end')
        room = get_object_or_404(Room, number=number)

        stays = stays_overlapping(
            start, end, Stay.objects.filter(room=room)).select_related('client')
        data = [{
            'client': ClientSerializer(s.client).data,
            'check_in': s.check_in,
            'check_out': s.check_out,
        } for s in stays]
        return Response({'room': room.number, 'start': start, 'end': end,
                         'count': len(data), 'clients': data})


# ---------- Запрос 2: количество клиентов из города ----------

class CityClientsView(APIView):
    """GET /api/analytics/city-clients/?city=Москва"""

    def get(self, request):
        city = request.query_params.get('city')
        if not city:
            raise ValidationError({'city': 'Укажите город.'})
        count = Client.objects.filter(city__iexact=city).count()
        return Response({'city': city, 'clients_count': count})


# ---------- Запрос 3: кто убирал номер клиента в день недели ----------

class CleanerView(APIView):
    """GET /api/analytics/cleaner/?client=1&weekday=0   (0 = понедельник ... 6 = воскресенье)"""

    def get(self, request):
        client = get_object_or_404(
            Client, pk=parse_int(request.query_params.get('client'), 'client'))
        weekday = parse_int(request.query_params.get('weekday'), 'weekday')
        if not 0 <= weekday <= 6:
            raise ValidationError({'weekday': 'День недели от 0 (пн) до 6 (вс).'})

        # все номера, в которых жил клиент
        rooms = Room.objects.filter(stays__client=client).distinct().select_related('floor')
        result = []
        for room in rooms:
            items = CleaningSchedule.objects.filter(
                floor=room.floor, weekday=weekday).select_related('employee')
            result.append({
                'room': room.number,
                'floor': room.floor.number,
                'employees': [EmployeeSerializer(i.employee).data for i in items],
            })
        return Response({'client': ClientSerializer(client).data,
                         'weekday': weekday, 'rooms': result})


# ---------- Запрос 4: количество свободных номеров ----------

class FreeRoomsView(APIView):
    """GET /api/analytics/free-rooms/?date=2026-12-28   (без date берётся сегодня)"""

    def get(self, request):
        value = request.query_params.get('date')
        day = parse_date(value, 'date') if value else date.today()
        busy = stays_overlapping(day, day).values_list('room_id', flat=True)
        free = Room.objects.exclude(id__in=busy).select_related('floor', 'room_type')
        data = [{'number': r.number, 'floor': r.floor.number,
                 'type': r.room_type.get_name_display()} for r in free]
        return Response({'date': day, 'free_count': len(data), 'rooms': data})


# ---------- Запрос 5: клиенты, жившие в те же дни, что и данный клиент ----------

class CohabitantsView(APIView):
    """GET /api/analytics/cohabitants/?client=2&start=2026-07-01&end=2026-12-31"""

    def get(self, request):
        client = get_object_or_404(
            Client, pk=parse_int(request.query_params.get('client'), 'client'))
        start = parse_date(request.query_params.get('start'), 'start')
        end = parse_date(request.query_params.get('end'), 'end')

        found = {}
        own = stays_overlapping(start, end, Stay.objects.filter(client=client))
        for s in own:
            # часть проживания клиента, попадающая в период
            lo = max(s.check_in, start)
            hi = min(s.check_out or date.max, end)
            others = stays_overlapping(
                lo, hi, Stay.objects.exclude(client=client)).select_related('client')
            for o in others:
                found[o.client_id] = o.client
        return Response({
            'client': ClientSerializer(client).data,
            'start': start, 'end': end,
            'count': len(found),
            'clients': ClientSerializer(found.values(), many=True).data,
        })


# ---------- Квартальный отчёт за текущий год ----------

def quarter_bounds(year, quarter):
    """Первый и последний день квартала"""
    start = date(year, 3 * quarter - 2, 1)
    next_start = date(year + 1, 1, 1) if quarter == 4 else date(year, 3 * quarter + 1, 1)
    return start, next_start - timedelta(days=1)


def nights_in_period(stay, start, end, today):
    """Сколько ночей проживание попадает в период. День выселения не оплачивается.
    Если клиент ещё живёт (check_out пустой), считаем до сегодняшнего дня."""
    stay_end = stay.check_out or today
    lo = max(stay.check_in, start)
    hi = min(stay_end, end + timedelta(days=1))
    return max((hi - lo).days, 0)


def build_quarter_report(year, quarter):
    start, end = quarter_bounds(year, quarter)
    today = date.today()

    # заготовка по каждому номеру
    per_room = {}
    for room in Room.objects.select_related('floor', 'room_type'):
        per_room[room.id] = {
            'room': room.number, 'floor': room.floor.number,
            'clients': set(), 'nights': 0, 'income': Decimal('0'),
        }

    stays = stays_overlapping(start, end).select_related('room__room_type')
    for s in stays:
        item = per_room[s.room_id]
        nights = nights_in_period(s, start, end, today)
        item['clients'].add(s.client_id)
        item['nights'] += nights
        item['income'] += nights * s.room.room_type.price_per_day

    rooms = [{
        'room': i['room'], 'floor': i['floor'],
        'clients_count': len(i['clients']),   # клиентов в номере за период
        'nights': i['nights'],
        'income': i['income'],                 # доход по номеру
    } for i in per_room.values()]

    # количество номеров на каждом этаже
    floors = [{'floor': f.number, 'rooms_count': f.rooms_count}
              for f in Floor.objects.annotate(rooms_count=Count('rooms'))]

    return {
        'year': year, 'quarter': quarter,
        'start': start, 'end': end,
        'rooms': rooms,
        'floors': floors,
        'total_income': sum((r['income'] for r in rooms), Decimal('0')),
    }


class QuarterlyReportView(APIView):
    """GET /api/reports/quarterly/            — все 4 квартала текущего года
       GET /api/reports/quarterly/?quarter=3  — один квартал
       GET /api/reports/quarterly/?year=2026  — другой год"""

    def get(self, request):
        year_value = request.query_params.get('year')
        year = parse_int(year_value, 'year') if year_value else date.today().year
        q_value = request.query_params.get('quarter')
        if q_value:
            quarter = parse_int(q_value, 'quarter')
            if quarter not in (1, 2, 3, 4):
                raise ValidationError({'quarter': 'Квартал от 1 до 4.'})
            quarters = [quarter]
        else:
            quarters = [1, 2, 3, 4]
        return Response([build_quarter_report(year, q) for q in quarters])