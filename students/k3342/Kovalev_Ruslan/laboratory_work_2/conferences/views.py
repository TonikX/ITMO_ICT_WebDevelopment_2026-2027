from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import render, get_object_or_404, redirect
from .forms import UserRegisterForm, RegistrationForm, ReviewForm, ConferenceForm
from .models import Conference, Topic, Registration


def is_admin(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


def register_view(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно.')
            return redirect('conference_list')
    else:
        form = UserRegisterForm()
    return render(request, 'conferences/register.html', {'form': form})


def conference_list(request):
    conferences = Conference.objects.prefetch_related('topics').all()
    topics = Topic.objects.all()

    query = request.GET.get('q', '').strip()
    topic_id = request.GET.get('topic', '').strip()

    if query:
        conferences = conferences.filter(
            Q(title__icontains=query)
            | Q(location__icontains=query)
            | Q(description__icontains=query)
        )

    if topic_id:
        conferences = conferences.filter(topics__id=topic_id)

    conferences = conferences.distinct()

    paginator = Paginator(conferences, 4)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'topics': topics,
        'query': query,
        'selected_topic': topic_id,
    }
    return render(request, 'conferences/conference_list.html', context)


def conference_detail(request, pk):
    conference = get_object_or_404(Conference.objects.prefetch_related('topics'), pk=pk)
    registrations = conference.registrations.select_related('author').all()
    reviews = conference.reviews.select_related('author').all()

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.conference = conference
            review.author = request.user
            review.save()
            messages.success(request, 'Отзыв добавлен.')
            return redirect('conference_detail', pk=conference.pk)
    else:
        review_form = ReviewForm(initial={
            'conference_start_date': conference.start_date,
            'conference_end_date': conference.end_date,
        })

    context = {
        'conference': conference,
        'registrations': registrations,
        'reviews': reviews,
        'review_form': review_form,
    }
    return render(request, 'conferences/conference_detail.html', context)


@login_required
def registration_create(request, conference_id):
    conference = get_object_or_404(Conference, pk=conference_id)
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            registration = form.save(commit=False)
            registration.conference = conference
            registration.author = request.user
            registration.save()
            messages.success(request, 'Вы успешно зарегистрировались на выступление.')
            return redirect('my_registrations')
    else:
        form = RegistrationForm()
    return render(request, 'conferences/registration_form.html', {
        'form': form,
        'conference': conference,
        'is_edit': False,
    })


@login_required
def my_registrations(request):
    registrations = Registration.objects.filter(author=request.user).select_related('conference')
    return render(request, 'conferences/my_registrations.html', {'registrations': registrations})


@login_required
def registration_update(request, pk):
    registration = get_object_or_404(Registration, pk=pk)
    if registration.author != request.user and not is_admin(request.user):
        return HttpResponseForbidden('Недостаточно прав для редактирования.')

    if request.method == 'POST':
        form = RegistrationForm(request.POST, instance=registration)
        if form.is_valid():
            form.save()
            messages.success(request, 'Регистрация обновлена.')
            return redirect('my_registrations')
    else:
        form = RegistrationForm(instance=registration)

    return render(request, 'conferences/registration_form.html', {
        'form': form,
        'conference': registration.conference,
        'is_edit': True,
    })


@login_required
def registration_delete(request, pk):
    registration = get_object_or_404(Registration, pk=pk)
    if registration.author != request.user and not is_admin(request.user):
        return HttpResponseForbidden('Недостаточно прав для удаления.')

    if request.method == 'POST':
        registration.delete()
        messages.success(request, 'Регистрация удалена.')
        return redirect('my_registrations')

    return render(request, 'conferences/registration_confirm_delete.html', {'registration': registration})


def participants_table(request):
    registrations = Registration.objects.select_related('conference', 'author').all()
    conferences = Conference.objects.all()

    conference_id = request.GET.get('conference', '').strip()
    status = request.GET.get('status', '').strip()
    query = request.GET.get('q', '').strip()

    if conference_id:
        registrations = registrations.filter(conference_id=conference_id)

    if status:
        registrations = registrations.filter(publication_status=status)

    if query:
        registrations = registrations.filter(
            Q(talk_title__icontains=query)
            | Q(author__username__icontains=query)
            | Q(author__first_name__icontains=query)
            | Q(author__last_name__icontains=query)
        )

    paginator = Paginator(registrations, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'conferences': conferences,
        'status_choices': Registration.STATUS_CHOICES,
        'selected_conference': conference_id,
        'selected_status': status,
        'query': query,
    }
    return render(request, 'conferences/participants_table.html', context)


@user_passes_test(is_admin)
def registration_set_status(request, pk):
    registration = get_object_or_404(Registration, pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('publication_status')
        valid_statuses = [choice[0] for choice in Registration.STATUS_CHOICES]
        if new_status in valid_statuses:
            registration.publication_status = new_status
            registration.save()
            messages.success(request, 'Результат выступления обновлён.')
    return redirect(request.META.get('HTTP_REFERER', 'participants_table'))


@user_passes_test(is_admin)
def conference_create(request):
    if request.method == 'POST':
        form = ConferenceForm(request.POST)
        if form.is_valid():
            conference = form.save()
            messages.success(request, 'Конференция создана.')
            return redirect('conference_detail', pk=conference.pk)
    else:
        form = ConferenceForm()
    return render(request, 'conferences/conference_form.html', {'form': form, 'is_edit': False})


@user_passes_test(is_admin)
def conference_update(request, pk):
    conference = get_object_or_404(Conference, pk=pk)
    if request.method == 'POST':
        form = ConferenceForm(request.POST, instance=conference)
        if form.is_valid():
            form.save()
            messages.success(request, 'Конференция обновлена.')
            return redirect('conference_detail', pk=conference.pk)
    else:
        form = ConferenceForm(instance=conference)
    return render(request, 'conferences/conference_form.html', {'form': form, 'is_edit': True})


@user_passes_test(is_admin)
def conference_delete(request, pk):
    conference = get_object_or_404(Conference, pk=pk)
    if request.method == 'POST':
        conference.delete()
        messages.success(request, 'Конференция удалена.')
        return redirect('conference_list')
    return render(request, 'conferences/conference_confirm_delete.html', {'conference': conference})