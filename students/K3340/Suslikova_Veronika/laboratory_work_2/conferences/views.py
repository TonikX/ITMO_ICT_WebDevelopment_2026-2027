from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.dateparse import parse_date
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import ConferenceReviewForm, SignUpForm, SpeakerRegistrationForm
from .models import Conference, ConferenceReview, SpeakerRegistration, Topic


class ConferenceListView(ListView):
    model = Conference
    template_engine = "jinja2"
    template_name = "conferences/conference_list.html"
    context_object_name = "conferences"
    paginate_by = 8

    def get_queryset(self):
        queryset = Conference.objects.select_related("venue").prefetch_related("topics")
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_published=True)

        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Q(description__icontains=query)
                | Q(venue__name__icontains=query)
                | Q(topics__name__icontains=query)
            )

        topic_id = self.request.GET.get("topic", "").strip()
        if topic_id.isdigit():
            queryset = queryset.filter(topics__id=int(topic_id))

        date_from = self.request.GET.get("date_from", "").strip()
        if parsed_date := parse_date(date_from):
            queryset = queryset.filter(start_date__gte=parsed_date)

        date_to = self.request.GET.get("date_to", "").strip()
        if parsed_date := parse_date(date_to):
            queryset = queryset.filter(start_date__lte=parsed_date)

        return queryset.distinct().order_by("start_date", "title")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "topics": Topic.objects.order_by("name"),
                "query": self.request.GET.get("q", ""),
                "selected_topic": self.request.GET.get("topic", ""),
                "date_from": self.request.GET.get("date_from", ""),
                "date_to": self.request.GET.get("date_to", ""),
            }
        )
        return context


class ConferenceDetailView(DetailView):
    model = Conference
    template_engine = "jinja2"
    template_name = "conferences/conference_detail.html"
    context_object_name = "conference"

    def get_queryset(self):
        queryset = Conference.objects.select_related("venue").prefetch_related(
            "topics", "reviews__author"
        )
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_published=True)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["user_registration"] = None
        context["user_review"] = None
        if self.request.user.is_authenticated:
            context["user_registration"] = SpeakerRegistration.objects.filter(
                conference=self.object, author=self.request.user
            ).first()
            context["user_review"] = ConferenceReview.objects.filter(
                conference=self.object, author=self.request.user
            ).first()
        return context


class SpeakerRegistrationCreateView(LoginRequiredMixin, CreateView):
    model = SpeakerRegistration
    template_engine = "jinja2"
    form_class = SpeakerRegistrationForm
    template_name = "conferences/registration_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.conference = get_object_or_404(
            Conference.objects.filter(is_published=True), slug=kwargs["slug"]
        )
        if request.user.is_authenticated and SpeakerRegistration.objects.filter(
            conference=self.conference, author=request.user
        ).exists():
            messages.info(request, "Вы уже подали заявку на эту конференцию.")
            return redirect("conference_detail", slug=self.conference.slug)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.conference = self.conference
        form.instance.author = self.request.user
        messages.success(self.request, "Заявка на выступление отправлена.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("conference_detail", kwargs={"slug": self.conference.slug})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["conference"] = self.conference
        return context


class SpeakerRegistrationOwnerMixin(LoginRequiredMixin):
    model = SpeakerRegistration

    def get_queryset(self):
        queryset = SpeakerRegistration.objects.select_related("conference", "author")
        if not self.request.user.is_staff:
            queryset = queryset.filter(author=self.request.user)
        return queryset

    def get_success_url(self):
        return reverse("conference_detail", kwargs={"slug": self.object.conference.slug})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["conference"] = self.object.conference
        return context


class SpeakerRegistrationUpdateView(SpeakerRegistrationOwnerMixin, UpdateView):
    template_engine = "jinja2"
    form_class = SpeakerRegistrationForm
    template_name = "conferences/registration_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Заявка обновлена.")
        return super().form_valid(form)


class SpeakerRegistrationDeleteView(SpeakerRegistrationOwnerMixin, DeleteView):
    template_engine = "jinja2"
    template_name = "conferences/registration_confirm_delete.html"

    def form_valid(self, form):
        messages.success(self.request, "Заявка удалена.")
        return super().form_valid(form)


class ConferenceReviewCreateView(LoginRequiredMixin, CreateView):
    model = ConferenceReview
    template_engine = "jinja2"
    form_class = ConferenceReviewForm
    template_name = "conferences/review_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.conference = get_object_or_404(
            Conference.objects.filter(is_published=True), slug=kwargs["slug"]
        )
        if request.user.is_authenticated and ConferenceReview.objects.filter(
            conference=self.conference, author=request.user
        ).exists():
            messages.info(
                request,
                "Вы уже оставили отзыв. Для каждой конференции доступен один отзыв.",
            )
            return redirect("conference_detail", slug=self.conference.slug)
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.conference = self.conference
        form.instance.author = self.request.user
        messages.success(self.request, "Спасибо за отзыв.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("conference_detail", kwargs={"slug": self.conference.slug})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["conference"] = self.conference
        return context


class ParticipantListView(ListView):
    model = SpeakerRegistration
    template_engine = "jinja2"
    template_name = "conferences/participants.html"
    context_object_name = "registrations"
    paginate_by = 20

    def get_queryset(self):
        queryset = SpeakerRegistration.objects.select_related(
            "conference", "author"
        ).filter(conference__is_published=True)

        conference_id = self.request.GET.get("conference", "").strip()
        if conference_id.isdigit():
            queryset = queryset.filter(conference_id=int(conference_id))

        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(conference__title__icontains=query)
                | Q(paper_title__icontains=query)
                | Q(author__first_name__icontains=query)
                | Q(author__last_name__icontains=query)
                | Q(affiliation__icontains=query)
            )
        return queryset.order_by(
            "conference__start_date", "conference__title", "author__last_name"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["conferences"] = Conference.objects.filter(is_published=True).order_by(
            "start_date", "title"
        )
        context["selected_conference"] = self.request.GET.get("conference", "")
        context["query"] = self.request.GET.get("q", "")
        return context


class MyRegistrationListView(LoginRequiredMixin, ListView):
    model = SpeakerRegistration
    template_engine = "jinja2"
    template_name = "conferences/my_registrations.html"
    context_object_name = "registrations"

    def get_queryset(self):
        return SpeakerRegistration.objects.filter(author=self.request.user).select_related(
            "conference"
        )


def sign_up(request):
    if request.user.is_authenticated:
        return redirect("conference_list")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Аккаунт создан. Добро пожаловать!")
            return redirect("conference_list")
    else:
        form = SignUpForm()

    return render(request, "conferences/signup.html", {"form": form}, using="jinja2")
