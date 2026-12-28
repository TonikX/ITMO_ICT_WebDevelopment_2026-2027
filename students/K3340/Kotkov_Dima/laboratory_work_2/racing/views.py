from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import EntryForm, ResultForm, ReviewForm
from .models import Race, Entry, Result


def calendar(request):
    today = timezone.localdate()
    q = request.GET.get("q", "").strip()
    stage = request.GET.get("stage", "")
    races = Race.objects.annotate(total=Count("entries")).order_by("date", "pk")
    if q:
        races = races.filter(Q(title__icontains=q) | Q(track__icontains=q))
    if stage == "past":
        races = races.filter(date__lt=today).order_by("-date", "pk")
    elif stage == "open":
        races = races.filter(date__gte=today)
    page = Paginator(races, 6).get_page(request.GET.get("page"))
    return render(
        request, "calendar.html", dict(page=page, today=today, q=q, stage=stage)
    )


def form_page(request, form, title):
    return render(request, "form.html", dict(form=form, title=title))


def signup(request):
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("home")
    return form_page(request, form, "Регистрация")


def signin(request):
    form = AuthenticationForm(
        request, data=request.POST if request.method == "POST" else None
    )
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect("home")
    return form_page(request, form, "Войти")


@require_POST
def signout(request):
    logout(request)
    return redirect("home")


@login_required
def mine(request):
    return render(
        request,
        "mine.html",
        dict(
            entries=Entry.objects.filter(user=request.user)
            .select_related("race")
            .order_by("race__date")
        ),
    )


def race(request, pk):
    race = get_object_or_404(Race, pk=pk)
    mine = (
        race.entries.filter(user=request.user).first()
        if request.user.is_authenticated
        else None
    )
    form = ReviewForm(request.POST if request.method == "POST" else None)
    if request.method == "POST":
        if not request.user.is_authenticated:
            raise PermissionDenied
        if form.is_valid():
            review = form.save(commit=False)
            review.race = race
            review.author = request.user
            review.save()
            return redirect("race", pk)
    drivers = race.entries.all().order_by("name")
    driver = request.GET.get("driver", "").strip()
    if driver:
        drivers = drivers.filter(
            Q(name__icontains=driver)
            | Q(team__icontains=driver)
            | Q(category__icontains=driver)
        )
    return render(
        request,
        "race.html",
        dict(
            race=race,
            mine=mine,
            form=form,
            driver=driver,
            drivers=drivers,
            results=Result.objects.filter(entry__race=race).select_related("entry"),
            reviews=race.reviews.select_related("author"),
            today=timezone.localdate(),
        ),
    )


@login_required
def enter(request, pk):
    race = get_object_or_404(Race, pk=pk, date__gte=timezone.localdate())
    if race.entries.filter(user=request.user).exists():
        return redirect("mine")
    form = EntryForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        Entry.objects.get_or_create(
            race=race, user=request.user, defaults=form.cleaned_data
        )
        return redirect("race", pk)
    return form_page(request, form, "Заявка · " + race.title)


@login_required
def edit(request, pk):
    entry = get_object_or_404(Entry, pk=pk, user=request.user)
    form = EntryForm(request.POST if request.method == "POST" else None, instance=entry)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("race", entry.race_id)
    return form_page(request, form, "Изменить заявку")


@login_required
@require_POST
def delete(request, pk):
    entry = get_object_or_404(Entry, pk=pk, user=request.user)
    if entry.results.exists():
        raise PermissionDenied("Для заявки уже опубликованы результаты")
    entry.delete()
    return redirect("race", entry.race_id)


@login_required
def result(request, pk=None, result_id=None):
    if not (request.user.is_staff or request.user.is_superuser):
        raise PermissionDenied
    record = get_object_or_404(Result, pk=result_id) if result_id else None
    entry = record.entry if record else get_object_or_404(Entry, pk=pk)
    form = ResultForm(
        request.POST if request.method == "POST" else None, instance=record
    )
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.entry = entry
        if entry.results.filter(heat=obj.heat).exclude(pk=obj.pk).exists():
            form.add_error("heat", "Заезд уже внесён. Измените его в таблице.")
        else:
            obj.save()
            return redirect("race", entry.race_id)
    return form_page(request, form, "Результат · " + entry.name)
