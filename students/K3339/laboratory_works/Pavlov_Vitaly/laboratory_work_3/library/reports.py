import calendar
from datetime import date, timedelta

from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Book, Hall, Issue, Reader, Registration
from .serializers import IssueDetailSerializer, MonthSerializer


# книги, которые сейчас на руках, вместе с читателем и экземпляром
def active_issues():
    return Issue.objects.filter(return_date=None).select_related("reader", "copy__book", "copy__hall")


# 1. Какие книги закреплены за заданным читателем?
class ReaderBooksView(APIView):
    def get(self, request, reader_id):
        reader = get_object_or_404(Reader, pk=reader_id)

        books = []
        for issue in active_issues().filter(reader=reader):
            books.append({
                "title": issue.copy.book.title,
                "cipher": issue.copy.book.cipher,
                "inventory_number": issue.copy.inventory_number,
                "issue_date": issue.issue_date,
            })
        return Response({"reader": str(reader), "books": books})


# 2. Кто из читателей взял книгу более месяца назад?
class LongIssuesView(APIView):
    def get(self, request):
        month_ago = timezone.localdate() - timedelta(days=30)
        issues = active_issues().filter(issue_date__lt=month_ago)
        return Response(IssueDetailSerializer(issues, many=True).data)


# 3. За кем закреплены книги, количество экземпляров которых не превышает двух?
class RareBooksView(APIView):
    def get(self, request):
        copies_count = Count("copies", filter=Q(copies__written_off_date=None))
        rare_books = Book.objects.annotate(copies_count=copies_count).filter(copies_count__lte=2)

        result = []
        for book in rare_books:
            for issue in active_issues().filter(copy__book=book):
                result.append({
                    "book": book.title,
                    "copies_count": book.copies_count,
                    "reader": str(issue.reader),
                    "issue_date": issue.issue_date,
                })
        return Response(result)


# 4. Сколько в библиотеке читателей младше 20 лет?
class YoungReadersView(APIView):
    def get(self, request):
        count = 0
        for registration in Registration.objects.filter(date_end=None).select_related("reader"):
            if registration.reader.age() < 20:
                count += 1
        return Response({"count": count})


# 5. Какой процент читателей имеет начальное, среднее, высшее образование и учёную степень?
class EducationView(APIView):
    def get(self, request):
        registrations = Registration.objects.filter(date_end=None)
        counts = registrations.aggregate(
            total=Count("id"),
            primary=Count("id", filter=Q(reader__education="primary")),
            secondary=Count("id", filter=Q(reader__education="secondary")),
            higher=Count("id", filter=Q(reader__education="higher")),
            degree=Count("id", filter=Q(reader__has_degree=True)),
        )

        result = {"total": counts["total"]}
        for name in ["primary", "secondary", "higher", "degree"]:
            percent = 0
            if counts["total"] > 0:
                percent = round(counts[name] * 100 / counts["total"], 1)
            result[name] = percent
        return Response(result)


# сколько периодов (начало, конец) захватывают этот день; день окончания уже не считается
def count_on_day(periods, day):
    count = 0
    for start, end in periods:
        if start <= day and (end is None or end > day):
            count += 1
    return count


# книги и читатели на каждый день месяца по залам и в целом
def daily_statistics(halls, year, month):
    copies = {}
    readers = {}
    for hall in halls:
        copies[hall.id] = list(hall.copies.values_list("acquired_date", "written_off_date"))
        readers[hall.id] = list(hall.registrations.values_list("date_start", "date_end"))

    days = []
    last_day = calendar.monthrange(year, month)[1]
    for number in range(1, last_day + 1):
        day = date(year, month, number)
        if day > timezone.localdate():
            break

        rows = []
        total_books = 0
        total_readers = 0
        for hall in halls:
            books_count = count_on_day(copies[hall.id], day)
            readers_count = count_on_day(readers[hall.id], day)
            total_books += books_count
            total_readers += readers_count
            rows.append({"hall": hall.name, "books": books_count, "readers": readers_count})

        days.append({"date": day, "halls": rows, "total": {"books": total_books, "readers": total_readers}})
    return days


# сколько читателей записалось за месяц в каждый зал и в библиотеку
def new_readers(halls, year, month):
    hall_counts = {}
    for hall in halls:
        hall_counts[hall.id] = 0
    total = 0

    for registration in Registration.objects.filter(date_start__year=year, date_start__month=month):
        # запись, которая закрылась в тот же день: значит, это переход или перерегистрация
        previous = Registration.objects.filter(
            reader=registration.reader, date_end=registration.date_start, id__lt=registration.id
        ).last()

        if previous is None:
            total += 1
        if previous is None or previous.hall_id != registration.hall_id:
            hall_counts[registration.hall_id] += 1

    rows = []
    for hall in halls:
        rows.append({"hall": hall.name, "count": hall_counts[hall.id]})
    return {"halls": rows, "total": total}


class MonthReportView(APIView):
    def get(self, request):
        serializer = MonthSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        year = serializer.validated_data["year"]
        month = serializer.validated_data["month"]

        halls = Hall.objects.all()
        return Response({
            "year": year,
            "month": month,
            "days": daily_statistics(halls, year, month),
            "new_readers": new_readers(halls, year, month),
        })
