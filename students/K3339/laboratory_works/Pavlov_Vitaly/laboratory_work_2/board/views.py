from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import UserPassesTestMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import HomeworkForm, SignUpForm, SubmissionForm
from .models import Homework, Subject, Submission, User


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("homework_list")
    else:
        form = SignUpForm()

    context = {
        "form": form,
        "title": "Регистрация",
    }
    return render(request, "board/form.html", context)


class HomeworkListView(ListView):
    model = Homework
    paginate_by = 5

    def get_queryset(self):
        homeworks = Homework.objects.all()

        search_text = self.request.GET.get("q")
        if search_text:
            # Q нужен, чтобы искать по теме ИЛИ по тексту
            homeworks = homeworks.filter(Q(title__icontains=search_text) | Q(text__icontains=search_text))

        subject_id = self.request.GET.get("subject")
        if subject_id:
            homeworks = homeworks.filter(subject_id=subject_id)

        return homeworks

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["subjects"] = Subject.objects.all()
        return context


def homework_detail(request, pk):
    homework = get_object_or_404(Homework, pk=pk)

    # работа текущего ученика по этому заданию (если он её уже сдал)
    submission = None
    if request.user.is_authenticated:
        submission = Submission.objects.filter(homework=homework, student=request.user).first()

    context = {
        "homework": homework,
        "submission": submission,
    }
    return render(request, "board/homework_detail.html", context)


# пускает на страницу только учителей (is_staff)
class StaffRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


class HomeworkCreateView(StaffRequiredMixin, CreateView):
    model = Homework
    form_class = HomeworkForm
    template_name = "board/form.html"
    extra_context = {"title": "Новое задание"}
    success_url = reverse_lazy("homework_list")

    def form_valid(self, form):
        # автор задания — тот учитель, который его создал
        form.instance.teacher = self.request.user
        return super().form_valid(form)


class HomeworkUpdateView(StaffRequiredMixin, UpdateView):
    model = Homework
    form_class = HomeworkForm
    template_name = "board/form.html"
    extra_context = {"title": "Изменение задания"}
    success_url = reverse_lazy("homework_list")


class HomeworkDeleteView(StaffRequiredMixin, DeleteView):
    model = Homework
    success_url = reverse_lazy("homework_list")


@login_required
def submit(request, pk):
    homework = get_object_or_404(Homework, pk=pk)
    submission = Submission.objects.filter(homework=homework, student=request.user).first()

    # оценённую работу менять уже нельзя
    if submission is not None and submission.grade is not None:
        return redirect("homework_detail", pk=pk)

    if request.method == "POST":
        # если работа уже была, форма её обновит, а не создаст новую
        form = SubmissionForm(request.POST, instance=submission)
        if form.is_valid():
            submission = form.save(commit=False)
            submission.homework = homework
            submission.student = request.user
            # при пересдаче дата сдачи обновляется
            submission.submitted_at = timezone.now()
            submission.save()
            return redirect("homework_detail", pk=pk)
    else:
        form = SubmissionForm(instance=submission)

    context = {
        "form": form,
        "title": homework.title,
    }
    return render(request, "board/form.html", context)


@login_required
def my_submissions(request):
    submissions = Submission.objects.filter(student=request.user).order_by("-submitted_at")

    context = {
        "submissions": submissions,
    }
    return render(request, "board/my_submissions.html", context)


@login_required
def grades(request):
    # список всех классов без повторов, например ["9А", "9Б"]
    classes = []
    for user in User.objects.all():
        if user.school_class != "" and user.school_class not in classes:
            classes.append(user.school_class)
    classes.sort()

    # какой класс показать: из фильтра, иначе свой, иначе первый в списке
    school_class = request.GET.get("school_class")
    if not school_class:
        school_class = request.user.school_class
    if not school_class and len(classes) > 0:
        school_class = classes[0]

    students = User.objects.filter(school_class=school_class, is_staff=False).order_by("last_name")
    homeworks = Homework.objects.order_by("issue_date", "id")

    # оценки учеников: grades_by_student[id ученика][id задания] = оценка
    grades_by_student = {}
    for submission in Submission.objects.filter(student__school_class=school_class):
        if submission.student_id not in grades_by_student:
            grades_by_student[submission.student_id] = {}
        grades_by_student[submission.student_id][submission.homework_id] = submission.grade

    # строка таблицы: ученик и его оценки по всем заданиям по порядку
    rows = []
    for student in students:
        student_grades = grades_by_student.get(student.id, {})
        marks = []
        for homework in homeworks:
            marks.append(student_grades.get(homework.id))
        rows.append({"student": student, "marks": marks})

    context = {
        "classes": classes,
        "school_class": school_class,
        "homeworks": homeworks,
        "rows": rows,
    }
    return render(request, "board/grades.html", context)
