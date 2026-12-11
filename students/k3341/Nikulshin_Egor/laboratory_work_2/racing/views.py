from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.utils import timezone
from django.core.exceptions import PermissionDenied
from .models import Race, Driver, Registration, Comment, RaceResult, Team
from .forms import (
    DriverForm,
    RegistrationForm,
    CommentForm,
    HeatForm,
    RaceResultForm,
)

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('race_list')
    else:
        form = AuthenticationForm()

    return render_racing(request, 'racing/login.html', {'form': form})


@login_required
@require_POST
def logout_view(request):
    logout(request)
    return redirect('race_list')

def race_list(request):
    races = Race.objects.all().order_by('date')

    # Поиск по названию гонки и месту проведения
    search_query = request.GET.get('q', '').strip()

    if search_query:
        from django.db.models import Q

        races = races.filter(
            Q(name__icontains=search_query) |
            Q(location__icontains=search_query)
        )

    # Фильтрация по конкретной дате
    selected_date = request.GET.get('date', '')

    if selected_date:
        races = races.filter(date=selected_date)

    # Получаем ID гонок, на которые пользователь уже записан
    registered_race_ids = []

    if request.user.is_authenticated:
        driver = Driver.objects.filter(user=request.user).first()

        if driver:
            registered_race_ids = list(
                Registration.objects.filter(
                    driver=driver
                ).values_list('race_id', flat=True)
            )

    # Пагинация: по 5 гонок на странице
    paginator = Paginator(races, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Сохраняем параметры поиска и фильтрации для ссылок пагинации
    query_params = request.GET.copy()
    query_params.pop('page', None)
    query_string = query_params.urlencode()

    today = timezone.localdate()

    return render_racing(request, 'racing/race_list.html', {
        'races': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
        'selected_date': selected_date,
        'query_string': query_string,
        'registered_race_ids': registered_race_ids,
        'today': today,
    })

@login_required
def create_driver(request):
    driver = Driver.objects.filter(user=request.user).first()

    # Если профиль уже существует, показываем его
    if driver:
        return render_racing(request, 'racing/driver_profile.html', {
            'driver': driver
        })

    # Если профиля нет, предлагаем создать его
    if request.method == 'POST':
        form = DriverForm(request.POST)

        if form.is_valid():
            driver = form.save(commit=False)
            driver.user = request.user
            driver.save()
            return redirect('create_driver')
    else:
        form = DriverForm()

    return render_racing(request, 'racing/create_driver.html', {
        'form': form
    })

@login_required
def register_for_race(request, race_id):
    race = get_object_or_404(Race, id=race_id)
    if race.date < timezone.localdate():
        return redirect('race_list')

    driver = Driver.objects.filter(user=request.user).first()

    if not driver:
        return redirect('create_driver')

    already_registered = Registration.objects.filter(
        driver=driver,
        race=race
    ).exists()

    if already_registered:
        return redirect('my_registrations')

    if request.method == 'POST':
        Registration.objects.create(
            driver=driver,
            race=race
        )
        return redirect('my_registrations')

    return render_racing(request, 'racing/register_for_race.html', {
        'race': race
    })

@login_required
def edit_driver(request):
    driver = get_object_or_404(Driver, user=request.user)

    if request.method == 'POST':
        form = DriverForm(request.POST, instance=driver)

        if form.is_valid():
            form.save()
            return redirect('race_list')
    else:
        form = DriverForm(instance=driver)

    return render_racing(request, 'racing/edit_driver.html', {
        'form': form,
        'driver': driver
    })

@login_required
def edit_registration(request, registration_id):
    registration = get_object_or_404(
        Registration,
        id=registration_id,
        driver__user=request.user
    )
    if registration.race.date < timezone.localdate():
        return redirect('my_registrations')

    if request.method == 'POST':
        form = RegistrationForm(
            request.POST,
            instance=registration
        )

        if form.is_valid():
            race = form.cleaned_data['race']

            already_registered = Registration.objects.filter(
                driver=registration.driver,
                race=race
            ).exclude(id=registration.id).exists()

            if already_registered:
                form.add_error(
                    'race',
                    'Вы уже зарегистрированы на эту гонку.'
                )
            else:
                form.save()
                return redirect('my_registrations')

    else:
        form = RegistrationForm(instance=registration)

    return render_racing(
        request,
        'racing/edit_registration.html',
        {
            'form': form,
            'registration': registration
        }
    )

@login_required
def delete_registration(request, registration_id):
    registration = get_object_or_404(
        Registration,
        id=registration_id,
        driver__user=request.user # удаление регистраций только нашего пользователя
    )

    if registration.race.date < timezone.localdate():
        return redirect('my_registrations')

    if request.method == 'POST':
        registration.delete()
        return redirect('my_registrations')

    return render_racing(
        request,
        'racing/delete_registration.html',
        {'registration': registration}
    )

@login_required
def my_registrations(request):
    registrations = Registration.objects.filter(
        driver__user=request.user
    ).select_related(
        'race',
        'driver',
        'driver__team'
    ).order_by('race__date')

    today = timezone.localdate()

    return render_racing(
        request,
        'racing/my_registrations.html',
        {
            'registrations': registrations,
            'today': today,
        }
    )

def race_detail(request, race_id):
    race = get_object_or_404(Race, id=race_id)

    today = timezone.localdate()
    is_finished = race.date < today

    comments = race.comments.select_related('author').order_by('-created_at')

    heats = []
    if is_finished:
        heats = race.heats.prefetch_related(
            'results__registration__driver__team'
        ).order_by('number')

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')

        form = CommentForm(
            request.POST,
            is_finished=is_finished
        )

        if form.is_valid():
            comment = form.save(commit=False)
            comment.race = race
            comment.author = request.user

            # Не позволяем передать оценку для ещё не прошедшей гонки.
            if not is_finished:
                comment.rating = None

            comment.save()
            return redirect('race_detail', race_id=race.id)
    else:
        form = CommentForm(is_finished=is_finished)

    return render_racing(request, 'racing/race_detail.html', {
        'race': race,
        'comments': comments,
        'heats': heats,
        'form': form,
        'is_finished': is_finished,
    })

@login_required
def manage_race(request, race_id):
    # Проверяем права администратора
    if not request.user.is_staff:
        raise PermissionDenied

    race = get_object_or_404(Race, id=race_id)

    heat_form = HeatForm()
    result_form = RaceResultForm(race=race)

    if request.method == 'POST':
        form_type = request.POST.get('form_type')

        # Добавление нового заезда
        if form_type == 'heat':
            heat_form = HeatForm(request.POST)

            if heat_form.is_valid():
                heat = heat_form.save(commit=False)
                heat.race = race
                heat.save()

                return redirect('manage_race', race_id=race.id)

        # Добавление результата участника
        elif form_type == 'result':
            result_form = RaceResultForm(
                request.POST,
                race=race
            )

            if result_form.is_valid():
                result_form.save()

                return redirect('race_detail', race_id=race.id)

    return render_racing(request, 'racing/manage_race.html', {
    'race': race,
    'heat_form': heat_form,
    'result_form': result_form,
    'heats': race.heats.all(),
})

def render_racing(request, template_name, context=None):
    return render(
        request,
        template_name,
        context=context,
        using='jinja2'
    )