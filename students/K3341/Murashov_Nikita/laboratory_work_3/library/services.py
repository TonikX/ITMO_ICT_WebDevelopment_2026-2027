"""Бизнес-логика библиотеки: транзакционные операции и аналитические выборки.

Не зависит от HTTP-слоя; все инварианты целостности проверяются здесь и дублируются
ограничениями БД в models.py.
"""
from calendar import monthrange
from collections import defaultdict
from datetime import date, datetime, time, timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import OuterRef, Subquery
from django.utils import timezone

from .models import (
    Book,
    BookCopy,
    BookLoan,
    HallAssignment,
    LibraryMembership,
    ReaderCard,
    ReadingHall,
    StockMovement,
)


def _now(dt=None):
    return dt or timezone.now()


def _subtract_one_calendar_month(d: date) -> date:
    """Сдвигает дату ровно на один календарный месяц назад с приведением дня (например, 31 марта -> 28/29 февраля)."""
    if d.month == 1:
        year, month = d.year - 1, 12
    else:
        year, month = d.year, d.month - 1
    day = min(d.day, monthrange(year, month)[1])
    return date(year, month, day)


def _subtract_years(d: date, years: int) -> date:
    """Вычитает целое число лет с безопасной обработкой 29 февраля."""
    try:
        return d.replace(year=d.year - years)
    except ValueError:
        return d.replace(year=d.year - years, day=28)


# ---------------------------------------------------------------------------
# Состояние экземпляров и читателей
# ---------------------------------------------------------------------------

def get_copy_current_hall(copy: BookCopy):
    """Текущий зал экземпляра по последнему движению фонда (None, если списан)."""
    last = copy.movements.order_by("-moved_at", "-id").select_related("to_hall").first()
    return last.to_hall if last else None


def get_copy_status(copy: BookCopy) -> str:
    hall = get_copy_current_hall(copy)
    if hall is None:
        return "written_off"
    if copy.loans.filter(closed_at__isnull=True).exists():
        return "on_loan"
    return "in_hall"


def get_active_membership(reader: ReaderCard):
    return reader.memberships.filter(closed_at__isnull=True).first()


def get_active_hall_assignment(reader: ReaderCard):
    membership = get_active_membership(reader)
    if not membership:
        return None
    return membership.hall_assignments.filter(ended_at__isnull=True).select_related("hall").first()


def active_copies_with_hall():
    """Экземпляры, не списанные на текущий момент, с аннотацией current_hall_id."""
    # Коррелированный подзапрос берёт to_hall_id последнего по времени движения каждого экземпляра;
    # если у последнего движения to_hall_id IS NULL, экземпляр считается списанным.
    latest_to_hall = (
        StockMovement.objects.filter(copy=OuterRef("pk"))
        .order_by("-moved_at", "-id")
        .values("to_hall_id")[:1]
    )
    return (
        BookCopy.objects.annotate(current_hall_id=Subquery(latest_to_hall))
        .filter(current_hall_id__isnull=False)
    )


# ---------------------------------------------------------------------------
# Операции с экземплярами фонда
# ---------------------------------------------------------------------------

@transaction.atomic
def receive_copy(*, book: Book, inventory_number: str, hall: ReadingHall, moved_at=None, note: str = "") -> BookCopy:
    """Приём нового физического экземпляра книги в фонд читального зала."""
    ts = _now(moved_at)
    copy = BookCopy.objects.create(book=book, inventory_number=inventory_number)
    StockMovement.objects.create(copy=copy, from_hall=None, to_hall=hall, moved_at=ts, note=note or "Приём в фонд")
    return copy


@transaction.atomic
def transfer_copy(*, copy: BookCopy, to_hall: ReadingHall, moved_at=None, note: str = "") -> StockMovement:
    """Перевод экземпляра из текущего зала в другой зал."""
    current_hall = get_copy_current_hall(copy)
    if current_hall is None:
        raise ValidationError("Списанный экземпляр нельзя перевести.")
    if current_hall.pk == to_hall.pk:
        raise ValidationError("Экземпляр уже находится в этом читальном зале.")
    if copy.loans.filter(closed_at__isnull=True).exists():
        raise ValidationError("Нельзя перевести экземпляр, который находится на руках у читателя.")
    return StockMovement.objects.create(
        copy=copy,
        from_hall=current_hall,
        to_hall=to_hall,
        moved_at=_now(moved_at),
        note=note or "Перевод между залами",
    )


@transaction.atomic
def write_off_copy(*, copy: BookCopy, moved_at=None, note: str = "", allow_open_loan: bool = False) -> StockMovement:
    """Списание экземпляра из фонда библиотеки."""
    current_hall = get_copy_current_hall(copy)
    if current_hall is None:
        raise ValidationError("Экземпляр уже списан.")
    if not allow_open_loan and copy.loans.filter(closed_at__isnull=True).exists():
        raise ValidationError("Экземпляр находится на руках. Закройте выдачу (возврат или утрата).")
    return StockMovement.objects.create(
        copy=copy,
        from_hall=current_hall,
        to_hall=None,
        moved_at=_now(moved_at),
        note=note or "Списание",
    )


# ---------------------------------------------------------------------------
# Операции с читателями, регистрациями и залами
# ---------------------------------------------------------------------------

@transaction.atomic
def enroll_reader(*, reader: ReaderCard, hall: ReadingHall, opened_at=None) -> LibraryMembership:
    """Открыть новую регистрацию читателя и закрепить его за читальным залом."""
    if get_active_membership(reader) is not None:
        raise ValidationError("У читателя уже есть действующая регистрация.")
    ts = _now(opened_at)
    membership = LibraryMembership.objects.create(reader=reader, opened_at=ts)
    HallAssignment.objects.create(membership=membership, hall=hall, started_at=ts)
    return membership


@transaction.atomic
def renew_reader(*, reader: ReaderCard, new_ticket_number: str | None = None, renewed_at=None) -> LibraryMembership:
    """Перерегистрация читателя: обновляет дату перерегистрации и (опционально) номер билета."""
    membership = get_active_membership(reader)
    if membership is None:
        raise ValidationError("Нет действующей регистрации для перерегистрации.")
    if new_ticket_number and new_ticket_number != reader.ticket_number:
        if ReaderCard.objects.filter(ticket_number=new_ticket_number).exclude(pk=reader.pk).exists():
            raise ValidationError("Читательский билет с таким номером уже существует.")
        reader.ticket_number = new_ticket_number
        reader.save(update_fields=["ticket_number"])
    membership.last_renewed_at = _now(renewed_at)
    membership.save(update_fields=["last_renewed_at"])
    return membership


@transaction.atomic
def transfer_reader_hall(*, reader: ReaderCard, new_hall: ReadingHall, transferred_at=None) -> HallAssignment:
    """Перевод читателя в другой читальный зал."""
    membership = get_active_membership(reader)
    if membership is None:
        raise ValidationError("У читателя нет действующей регистрации.")
    current = membership.hall_assignments.filter(ended_at__isnull=True).first()
    if current and current.hall_id == new_hall.pk:
        raise ValidationError("Читатель уже закреплён за этим залом.")
    ts = _now(transferred_at)
    if current:
        current.ended_at = ts
        current.save(update_fields=["ended_at"])
    return HallAssignment.objects.create(membership=membership, hall=new_hall, started_at=ts)


@transaction.atomic
def exclude_reader(*, reader: ReaderCard, closed_at=None) -> LibraryMembership:
    """Исключить читателя: закрывает текущее закрепление и регистрацию."""
    membership = get_active_membership(reader)
    if membership is None:
        raise ValidationError("У читателя нет действующей регистрации.")
    ts = _now(closed_at)
    membership.hall_assignments.filter(ended_at__isnull=True).update(ended_at=ts)
    membership.closed_at = ts
    membership.save(update_fields=["closed_at"])
    return membership


@transaction.atomic
def exclude_overdue_readers(as_of=None) -> list[ReaderCard]:
    """Исключить читателей, записанных более года назад и ни разу не прошедших перерегистрацию."""
    ts = _now(as_of)
    cutoff = ts - timedelta(days=365)
    overdue_memberships = LibraryMembership.objects.filter(
        closed_at__isnull=True,
        last_renewed_at__isnull=True,
        opened_at__lt=cutoff,
    ).select_related("reader", "reader__user")
    excluded = []
    for membership in overdue_memberships:
        membership.hall_assignments.filter(ended_at__isnull=True).update(ended_at=ts)
        membership.closed_at = ts
        membership.save(update_fields=["closed_at"])
        excluded.append(membership.reader)
    return excluded


# ---------------------------------------------------------------------------
# Операции выдачи и возврата книг
# ---------------------------------------------------------------------------

@transaction.atomic
def issue_loan(*, copy: BookCopy, reader: ReaderCard, issued_at=None) -> BookLoan:
    """Выдача доступного экземпляра читателю из фонда его читального зала."""
    assignment = get_active_hall_assignment(reader)
    if assignment is None:
        raise ValidationError("У читателя нет действующей регистрации и закрепления за залом.")
    copy_hall = get_copy_current_hall(copy)
    if copy_hall is None:
        raise ValidationError("Экземпляр списан и не может быть выдан.")
    if copy_hall.pk != assignment.hall_id:
        raise ValidationError(
            f"Экземпляр находится в зале №{copy_hall.number}, а читатель закреплён за залом №{assignment.hall.number}."
        )
    if copy.loans.filter(closed_at__isnull=True).exists():
        raise ValidationError("Этот экземпляр уже выдан другому читателю.")
    return BookLoan.objects.create(
        copy=copy,
        reader=reader,
        hall=copy_hall,
        issued_at=_now(issued_at),
    )


@transaction.atomic
def return_loan(*, loan: BookLoan, closed_at=None) -> BookLoan:
    """Оформить возврат книги."""
    if not loan.is_open:
        raise ValidationError("Эта выдача уже закрыта.")
    loan.closed_at = _now(closed_at)
    loan.close_reason = BookLoan.CloseReason.RETURNED
    loan.save(update_fields=["closed_at", "close_reason"])
    return loan


@transaction.atomic
def mark_loan_lost(*, loan: BookLoan, closed_at=None, note: str = "") -> BookLoan:
    """Зафиксировать утрату книги: закрывает выдачу (LOST) и списывает экземпляр в одной транзакции."""
    if not loan.is_open:
        raise ValidationError("Эта выдача уже закрыта.")
    ts = _now(closed_at)
    loan.closed_at = ts
    loan.close_reason = BookLoan.CloseReason.LOST
    loan.save(update_fields=["closed_at", "close_reason"])
    write_off_copy(
        copy=loan.copy,
        moved_at=ts,
        note=note or f"Утрата по выдаче #{loan.pk}",
        allow_open_loan=True,
    )
    return loan


# ---------------------------------------------------------------------------
# Вложенные выборки (1:N и M:N)
# ---------------------------------------------------------------------------

def get_hall_current_readers(hall: ReadingHall):
    """Текущие читатели зала (1:N)."""
    return (
        ReaderCard.objects.filter(
            memberships__closed_at__isnull=True,
            memberships__hall_assignments__hall=hall,
            memberships__hall_assignments__ended_at__isnull=True,
        )
        .select_related("user")
        .distinct()
    )


def get_book_halls_distribution(book: Book) -> list[dict]:
    """Распределение активных экземпляров книги по залам (M:N)."""
    copies = list(active_copies_with_hall().filter(book=book))
    open_copy_ids = set(
        BookLoan.objects.filter(copy__book=book, closed_at__isnull=True).values_list("copy_id", flat=True)
    )
    counts = defaultdict(lambda: {"copies_count": 0, "available_count": 0})
    for copy in copies:
        counts[copy.current_hall_id]["copies_count"] += 1
        if copy.pk not in open_copy_ids:
            counts[copy.current_hall_id]["available_count"] += 1

    halls = ReadingHall.objects.filter(pk__in=counts.keys()).order_by("number")
    return [
        {
            "hall_id": hall.pk,
            "hall_number": hall.number,
            "hall_name": hall.name,
            "copies_count": counts[hall.pk]["copies_count"],
            "available_count": counts[hall.pk]["available_count"],
        }
        for hall in halls
    ]


# ---------------------------------------------------------------------------
# 5 аналитических запросов варианта 2
# ---------------------------------------------------------------------------

def report_reader_books(reader: ReaderCard):
    """1. Какие книги закреплены за заданным читателем?"""
    return (
        BookLoan.objects.filter(reader=reader, closed_at__isnull=True)
        .select_related("copy", "copy__book", "hall")
        .order_by("issued_at")
    )


def report_overdue_readers(as_of: date | None = None):
    """2. Кто из читателей взял книгу более календарного месяца назад?"""
    today = as_of or timezone.localdate()
    threshold_date = _subtract_one_calendar_month(today)
    threshold_dt = timezone.make_aware(datetime.combine(threshold_date, time.min))
    return (
        BookLoan.objects.filter(closed_at__isnull=True, issued_at__lt=threshold_dt)
        .select_related("reader", "reader__user", "copy", "copy__book", "hall")
        .order_by("issued_at")
    )


def report_rare_book_holders(max_copies: int = 2):
    """3. За кем закреплены книги, число экземпляров которых в библиотеке ≤ 2?"""
    counts_by_book = defaultdict(int)
    for copy in active_copies_with_hall().only("id", "book_id"):
        counts_by_book[copy.book_id] += 1
    rare_book_ids = [book_id for book_id, cnt in counts_by_book.items() if cnt <= max_copies]
    loans = (
        BookLoan.objects.filter(closed_at__isnull=True, copy__book_id__in=rare_book_ids)
        .select_related("reader", "reader__user", "copy", "copy__book", "hall")
        .order_by("copy__book__title", "issued_at")
    )
    return [
        {
            "loan_id": loan.pk,
            "reader_id": loan.reader_id,
            "ticket_number": loan.reader.ticket_number,
            "reader_name": loan.reader.user.get_full_name(),
            "book_id": loan.copy.book_id,
            "book_title": loan.copy.book.title,
            "book_cipher": loan.copy.book.cipher,
            "inventory_number": loan.copy.inventory_number,
            "total_copies_in_library": counts_by_book[loan.copy.book_id],
            "issued_at": loan.issued_at,
        }
        for loan in loans
    ]


def report_readers_under_20(as_of: date | None = None):
    """4. Сколько в библиотеке читателей младше 20 лет?"""
    today = as_of or timezone.localdate()
    min_birth_date = _subtract_years(today, 20)
    qs = (
        ReaderCard.objects.filter(
            memberships__closed_at__isnull=True,
            birth_date__gt=min_birth_date,
        )
        .select_related("user")
        .distinct()
    )
    return {
        "as_of": today.isoformat(),
        "count": qs.count(),
        "readers": [
            {
                "id": r.pk,
                "ticket_number": r.ticket_number,
                "full_name": r.user.get_full_name(),
                "birth_date": r.birth_date.isoformat(),
            }
            for r in qs
        ],
    }


def report_education_stats():
    """5. Процентное распределение действующих читателей по образованию и отдельно доля с учёной степенью."""
    qs = ReaderCard.objects.filter(memberships__closed_at__isnull=True).distinct()
    total = qs.count()

    def pct(value: int) -> float:
        return round((value / total) * 100, 2) if total else 0.0

    education = {}
    for code, label in ReaderCard.Education.choices:
        cnt = qs.filter(education=code).count()
        education[code] = {"label": label, "count": cnt, "percent": pct(cnt)}

    degree_count = qs.filter(has_academic_degree=True).count()
    return {
        "total_active_readers": total,
        "education": education,
        "academic_degree": {
            "count": degree_count,
            "percent": pct(degree_count),
        },
    }


# ---------------------------------------------------------------------------
# Месячный отчёт по библиотеке
# ---------------------------------------------------------------------------

def report_monthly(year: int, month: int) -> dict:
    """Месячный отчёт: по каждому дню число экземпляров и читателей по залам и итого,
    плюс количество новых записей за месяц по залам и итого.
    """
    days_in_month = monthrange(year, month)[1]
    halls = list(ReadingHall.objects.order_by("number"))
    tz = timezone.get_current_timezone()

    month_start = timezone.make_aware(datetime(year, month, 1, 0, 0, 0), tz)
    next_month_start = timezone.make_aware(
        datetime(year + (1 if month == 12 else 0), 1 if month == 12 else month + 1, 1, 0, 0, 0),
        tz,
    )

    movements = list(
        StockMovement.objects.filter(moved_at__lt=next_month_start)
        .order_by("moved_at", "id")
        .values("copy_id", "to_hall_id", "moved_at")
    )
    assignments = list(
        HallAssignment.objects.filter(started_at__lt=next_month_start)
        .values("membership_id", "hall_id", "started_at", "ended_at")
    )

    # Ежедневные снимки на конец каждого дня: движения применяются инкрементально
    # за один линейный проход (two-pointer) поверх отсортированного журнала StockMovement.
    daily = []
    mov_idx = 0
    copy_state: dict[int, int | None] = {}

    for day in range(1, days_in_month + 1):
        day_date = date(year, month, day)
        day_end = timezone.make_aware(datetime.combine(day_date + timedelta(days=1), time.min), tz)

        while mov_idx < len(movements) and movements[mov_idx]["moved_at"] < day_end:
            m = movements[mov_idx]
            copy_state[m["copy_id"]] = m["to_hall_id"]
            mov_idx += 1

        copies_by_hall = defaultdict(int)
        for hall_id in copy_state.values():
            if hall_id is not None:
                copies_by_hall[hall_id] += 1

        readers_by_hall = defaultdict(set)
        for a in assignments:
            if a["started_at"] < day_end and (a["ended_at"] is None or a["ended_at"] >= day_end):
                readers_by_hall[a["hall_id"]].add(a["membership_id"])

        per_hall = [
            {
                "hall_id": h.pk,
                "hall_number": h.number,
                "hall_name": h.name,
                "books_count": copies_by_hall[h.pk],
                "readers_count": len(readers_by_hall[h.pk]),
            }
            for h in halls
        ]
        daily.append(
            {
                "date": day_date.isoformat(),
                "total_books": sum(item["books_count"] for item in per_hall),
                "total_readers": sum(item["readers_count"] for item in per_hall),
                "halls": per_hall,
            }
        )

    # Новые записи за месяц (разбивка по залу первого закрепления в этой регистрации)
    new_memberships = LibraryMembership.objects.filter(
        opened_at__gte=month_start,
        opened_at__lt=next_month_start,
    ).prefetch_related("hall_assignments")

    new_by_hall = defaultdict(int)
    for membership in new_memberships:
        first_assignment = membership.hall_assignments.order_by("started_at", "id").first()
        if first_assignment:
            new_by_hall[first_assignment.hall_id] += 1

    new_registrations_by_hall = [
        {
            "hall_id": h.pk,
            "hall_number": h.number,
            "hall_name": h.name,
            "new_readers": new_by_hall[h.pk],
        }
        for h in halls
    ]

    return {
        "year": year,
        "month": month,
        "new_registrations_total": sum(item["new_readers"] for item in new_registrations_by_hall),
        "new_registrations_by_hall": new_registrations_by_hall,
        "daily": daily,
    }
