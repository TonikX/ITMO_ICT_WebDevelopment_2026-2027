from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q, Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST, require_http_methods
from .forms import RegistrationForm, CommentForm
from .models import Race, Registration, Result, Comment, CarClass


def home(request):
    latest = (
        Race.objects.filter(
            status=Race.Status.FINISHED, registrations__results__isnull=False
        )
        .distinct()
        .first()
    )
    results = Result.objects.none()
    if latest:
        last_run = (
            Result.objects.filter(registration__race=latest)
            .order_by("-run_number")
            .values_list("run_number", flat=True)
            .first()
        )
        results = Result.objects.filter(
            registration__race=latest, run_number=last_run
        ).select_related("registration")[:3]
    return render(
        request,
        "racing/home.html",
        {
            "latest": latest,
            "results": results,
            "upcoming": Race.objects.filter(status=Race.Status.UPCOMING).order_by(
                "date"
            )[:3],
            "race_count": Race.objects.count(),
            "driver_count": Registration.objects.values("full_name", "team")
            .distinct()
            .count(),
            "team_count": Registration.objects.values("team").distinct().count(),
            "result_count": Result.objects.count(),
        },
    )


def race_list(request):
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    races = Race.objects.annotate(participant_count=Count("registrations")).order_by(
        "-date", "-pk"
    )
    if q:
        races = races.filter(
            Q(title__icontains=q)
            | Q(location__icontains=q)
            | Q(discipline__icontains=q)
        )
    if status in Race.Status.values:
        races = races.filter(status=status)
    return render(
        request,
        "racing/races.html",
        {
            "page_obj": Paginator(races, 6).get_page(request.GET.get("page")),
            "q": q,
            "status": status,
            "statuses": Race.Status.choices,
        },
    )


def race_detail(request, pk):
    race = get_object_or_404(Race, pk=pk)
    return render(
        request,
        "racing/detail.html",
        {
            "race": race,
            "drivers": race.registrations.all(),
            "results": Result.objects.filter(registration__race=race).select_related(
                "registration"
            ),
            "comments": race.comments.select_related("author"),
            "form": CommentForm(initial={"run_date": race.date}),
        },
    )


def drivers(request):
    q = request.GET.get("q", "").strip()
    car_class = request.GET.get("car_class", "")
    qs = Registration.objects.select_related("race")
    if q:
        qs = qs.filter(
            Q(full_name__icontains=q)
            | Q(team__icontains=q)
            | Q(car_description__icontains=q)
        )
    if car_class in CarClass.values:
        qs = qs.filter(car_class=car_class)
    return render(
        request,
        "racing/drivers.html",
        {
            "page_obj": Paginator(qs, 6).get_page(request.GET.get("page")),
            "q": q,
            "car_class": car_class,
            "classes": CarClass.choices,
        },
    )


def leaderboard(request):
    races = Race.objects.filter(registrations__results__isnull=False).distinct()
    selected = request.GET.get("race", "")
    race = (
        races.filter(pk=int(selected)).first()
        if selected.isdecimal() and len(selected) < 18
        else races.first()
    )
    results = (
        Result.objects.filter(registration__race=race).select_related("registration")
        if race
        else Result.objects.none()
    )
    return render(
        request,
        "racing/leaderboard.html",
        {"races": races, "race": race, "results": results},
    )


@require_http_methods(["GET", "POST"])
def signup(request):
    if request.user.is_authenticated:
        return redirect("racing:home")
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        messages.success(request, "Добро пожаловать на фестиваль!")
        return redirect("racing:home")
    return render(request, "registration/signup.html", {"form": form})


@login_required
@require_http_methods(["GET", "POST"])
def register_driver(request, pk):
    race = get_object_or_404(Race, pk=pk)
    if race.status != Race.Status.UPCOMING:
        messages.error(request, "Регистрация на эту гонку закрыта.")
        return redirect("racing:race_detail", pk=pk)
    form = RegistrationForm(
        request.POST if request.method == "POST" else None,
        race=race,
        owner=request.user,
    )
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.race = race
        obj.owner = request.user
        try:
            with transaction.atomic():
                obj.save()
        except IntegrityError:
            form.add_error("full_name", "Этот гонщик уже зарегистрирован.")
        else:
            messages.success(request, "Гонщик зарегистрирован.")
            return redirect("racing:profile")
    return render(
        request,
        "racing/form.html",
        {"form": form, "title": "Регистрация гонщика", "race": race},
    )


@login_required
@require_http_methods(["GET", "POST"])
def edit_registration(request, pk):
    obj = get_object_or_404(
        Registration.objects.select_related("race"), pk=pk, owner=request.user
    )
    form = RegistrationForm(
        request.POST if request.method == "POST" else None,
        instance=obj,
        race=obj.race,
        owner=request.user,
    )
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            form.add_error("full_name", "Этот гонщик уже зарегистрирован.")
        else:
            messages.success(request, "Регистрация обновлена.")
            return redirect("racing:profile")
    return render(
        request,
        "racing/form.html",
        {"form": form, "title": "Изменить регистрацию", "race": obj.race},
    )


@login_required
@require_http_methods(["GET", "POST"])
def delete_registration(request, pk):
    obj = get_object_or_404(
        Registration.objects.select_related("race"), pk=pk, owner=request.user
    )
    if request.method == "POST":
        obj.delete()
        messages.success(request, "Регистрация удалена.")
        return redirect("racing:profile")
    return render(request, "racing/delete.html", {"registration": obj})


@login_required
@require_POST
def add_comment(request, pk):
    race = get_object_or_404(Race, pk=pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        obj = form.save(commit=False)
        obj.race = race
        obj.author = request.user
        obj.save()
        messages.success(request, "Комментарий опубликован.")
        return redirect("racing:race_detail", pk=pk)
    return render(
        request,
        "racing/detail.html",
        {
            "race": race,
            "drivers": race.registrations.all(),
            "results": Result.objects.filter(registration__race=race).select_related(
                "registration"
            ),
            "comments": race.comments.select_related("author"),
            "form": form,
        },
        status=400,
    )


@login_required
def profile(request):
    return render(
        request,
        "racing/profile.html",
        {
            "registrations": request.user.race_registrations.select_related("race"),
            "comments": request.user.race_comments.select_related("race"),
        },
    )
