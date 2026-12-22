from django.shortcuts import redirect, render, get_object_or_404
from django.views.generic import DetailView, ListView
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.forms import modelform_factory
from django import forms

from .forms import PresentationRegistrationForm, ReviewForm
from .models import Conference, PresentationRegistration, Topic


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = UserCreationForm()

    return render(request, "conferences/signup.html", {"form": form})


class ConferenceListView(ListView):
    model = Conference
    template_name = "conferences/conference_list.html"
    context_object_name = "conferences"
    paginate_by = 3

    def get_queryset(self):
        conferences = Conference.objects.all().order_by("start_date", "pk")

        query = self.request.GET.get("q", "").strip()
        topic_id = self.request.GET.get("topic", "")

        if query:
            conferences = conferences.filter(title__icontains=query)

        if topic_id.isdigit():
            conferences = conferences.filter(topics__pk=int(topic_id))

        return conferences

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        topic_id = self.request.GET.get("topic", "")
        context["topics"] = Topic.objects.all().order_by("name")
        context["query"] = self.request.GET.get("q", "").strip()
        context["selected_topic"] = int(topic_id) if topic_id.isdigit() else None

        return context


class ConferenceDetailView(DetailView):
    model = Conference
    template_name = "conferences/conference_detail.html"
    context_object_name = "conference"


@login_required
def create_conference(request):
    if not request.user.is_staff:
        raise PermissionDenied

    ConferenceForm = modelform_factory(
        Conference,
        fields=(
            "title", "topics", "location", "location_description",
            "start_date", "end_date", "description",
            "participation_conditions",
        ),
        widgets={
            "topics": forms.CheckboxSelectMultiple(),
        },
    )

    if request.method == "POST":
        form = ConferenceForm(request.POST)
        if form.is_valid():
            conference = form.save()
            return redirect("conferences:detail", pk=conference.pk)
    else:
        form = ConferenceForm()

    for name, field in form.fields.items():
        if name != "topics":
            field.widget.attrs["class"] = "form-control"

    return render(
        request,
        "conferences/conference_form.html",
        {"form": form},
    )


@login_required
def create_registration(request, pk):
    conference = get_object_or_404(Conference, pk=pk)

    if PresentationRegistration.objects.filter(conference=conference, author=request.user).exists():
        return redirect("conferences:my_registrations")

    if request.method == "POST":
        form = PresentationRegistrationForm(request.POST)
        if form.is_valid():
            registration = form.save(commit=False)
            registration.conference = conference
            registration.author = request.user
            registration.save()
            return redirect("conferences:my_registrations")
    else:
        form = PresentationRegistrationForm()

    return render(
        request,
        "conferences/registration_form.html",
        {"form": form, "conference": conference},
    )


@login_required
def my_registrations(request):
    registrations = PresentationRegistration.objects.filter(author=request.user).select_related("conference")

    return render(
        request,
        "conferences/my_registrations.html",
        {"registrations": registrations},
    )

@login_required
def update_registration(request, pk):
    registration = get_object_or_404(
        PresentationRegistration,
        pk=pk,
        author=request.user,
    )

    if request.method == "POST":
        form = PresentationRegistrationForm(request.POST, instance=registration)
        if form.is_valid():
            form.save()
            return redirect("conferences:my_registrations")
    else:
        form = PresentationRegistrationForm(instance=registration)

    return render(
        request,
        "conferences/registration_form.html",
        {
            "form": form,
            "conference": registration.conference,
            "registration": registration,
        },
    )


@login_required
def delete_registration(request, pk):
    registration = get_object_or_404(
        PresentationRegistration,
        pk=pk,
        author=request.user,
    )

    if request.method == "POST":
        registration.delete()
        return redirect("conferences:my_registrations")

    return render(
        request,
        "conferences/registration_confirm_delete.html",
        {"registration": registration},
    )

@login_required
def create_review(request, pk):
    conference = get_object_or_404(Conference, pk=pk)

    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.conference = conference
            review.author = request.user
            review.save()
            return redirect("conferences:detail", pk=conference.pk)
    else:
        form = ReviewForm()

    return render(
        request,
        "conferences/review_form.html",
        {"form": form, "conference": conference},
    )

def participants_table(request):
    conferences = Conference.objects.prefetch_related("registrations__author").order_by("title")

    return render(
        request,
        "conferences/participants_table.html",
        {"conferences": conferences},
    )
