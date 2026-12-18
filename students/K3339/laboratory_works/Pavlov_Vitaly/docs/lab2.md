# Лабораторная работа №2. Простой сайт на Django

**Студент:** Павлов Виталий, группа K3339

**Цель работы:** овладеть практическими навыками реализации web-сервисов средствами Django.

**Средства:** Python 3.11, Django 5.2, PostgreSQL 17, Bootstrap 5.

## Вариант 2. Доска домашних заданий

О домашнем задании хранится предмет, преподаватель, дата выдачи, период выполнения, текст задания
и информация о штрафах. Нужно реализовать:

- регистрацию новых пользователей;
- просмотр домашних заданий по всем дисциплинам;
- сдачу домашних заданий в текстовом виде;
- выставление оценки учителем через Django-admin;
- таблицу оценок всех учеников класса.

## Модель данных

| Модель | Назначение | Поля |
|---|---|---|
| `User` | пользователь, расширяет `AbstractUser` | стандартные поля и `school_class` (класс) |
| `Subject` | предмет | `name` |
| `Homework` | домашнее задание | `subject`, `teacher`, `title`, `text`, `issue_date`, `deadline`, `penalty` |
| `Submission` | сданная работа | `homework`, `student`, `text`, `submitted_at`, `grade` |

Задание связано с предметом и учителем внешними ключами. Сданная работа связывает ученика и задание,
пара «задание — ученик» уникальна, поэтому у ученика одна работа на задание. Оценка хранится в сданной
работе и пустая, пока учитель её не поставил. Учителем считается пользователь с флагом `is_staff`.

`board/models.py`

```python
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    school_class = models.CharField("Класс", max_length=10, blank=True)

    def __str__(self):
        full_name = self.get_full_name()
        if full_name == "":
            return self.username
        return full_name


class Subject(models.Model):
    name = models.CharField("Название", max_length=100)

    class Meta:
        verbose_name = "Предмет"
        verbose_name_plural = "Предметы"

    def __str__(self):
        return self.name


class Homework(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, verbose_name="Предмет")
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="Преподаватель")
    title = models.CharField("Тема", max_length=200)
    text = models.TextField("Текст задания")
    # функция без скобок: сегодняшняя дата берётся в момент создания задания
    issue_date = models.DateField("Дата выдачи", default=timezone.localdate)
    deadline = models.DateField("Срок сдачи")
    penalty = models.CharField("Штрафы", max_length=200, blank=True)

    class Meta:
        verbose_name = "Домашнее задание"
        verbose_name_plural = "Домашние задания"
        # минус = сортировка по убыванию, сначала новые
        ordering = ["-issue_date", "-id"]

    def __str__(self):
        return f"{self.subject}: {self.title}"


class Submission(models.Model):
    GRADES = [(2, "2"), (3, "3"), (4, "4"), (5, "5")]

    homework = models.ForeignKey(
        Homework, on_delete=models.CASCADE, related_name="submissions", verbose_name="Задание"
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="submissions", verbose_name="Ученик"
    )
    text = models.TextField("Ответ")
    # ставится только при создании, поэтому оценка в админке дату не меняет
    submitted_at = models.DateTimeField("Дата сдачи", auto_now_add=True)
    grade = models.PositiveSmallIntegerField("Оценка", choices=GRADES, null=True, blank=True)

    class Meta:
        verbose_name = "Сданная работа"
        verbose_name_plural = "Сданные работы"
        # один ученик сдаёт одно задание только один раз
        unique_together = ["homework", "student"]

    def __str__(self):
        return f"{self.student} — {self.homework}"
```

## Представления

`board/views.py`

```python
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
```

`board/urls.py`

```python
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views
from .forms import LoginForm

urlpatterns = [
    path("", views.HomeworkListView.as_view(), name="homework_list"),
    path("homework/create/", views.HomeworkCreateView.as_view(), name="homework_create"),
    path("homework/<int:pk>/", views.homework_detail, name="homework_detail"),
    path("homework/<int:pk>/update/", views.HomeworkUpdateView.as_view(), name="homework_update"),
    path("homework/<int:pk>/delete/", views.HomeworkDeleteView.as_view(), name="homework_delete"),
    path("homework/<int:pk>/submit/", views.submit, name="submit"),
    path("my/", views.my_submissions, name="my_submissions"),
    path("grades/", views.grades, name="grades"),
    path("signup/", views.signup, name="signup"),
    path("login/", LoginView.as_view(
        template_name="board/form.html",
        authentication_form=LoginForm,
        extra_context={"title": "Вход"},
    ), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
]
```

Формы лежат в `board/forms.py`, это `ModelForm` для задания и ответа и `UserCreationForm` с полем
«Класс» для регистрации. Все страницы наследуются от `base.html` и оформлены на Bootstrap.

## Интерфейсы

### Регистрация и вход

Адреса `/signup/` и `/login/`. При регистрации указывается класс, после неё пользователь сразу входит.

![Регистрация](img/lab2/signup.png)

### Список заданий

Главная страница доступна без входа. Задания выводятся по 5 на страницу (`paginate_by`). Над списком
поиск по теме и тексту и фильтр по предмету, они работают вместе и сохраняются при переходе по страницам.

![Список заданий](img/lab2/list.png)

![Поиск и фильтр](img/lab2/search.png)

### Страница задания и сдача работы

Ученик видит текст задания, сроки и штрафы. Работа сдаётся текстом. Пока оценки нет, ответ можно
изменить, при этом обновляется дата сдачи. После проверки ответ закрывается и показывается оценка.
Выставление оценки в админке дату сдачи не меняет.

![Задание у ученика](img/lab2/detail_student.png)

### Мои работы

Список сданных работ ученика с оценками.

![Мои работы](img/lab2/my.png)

### Таблица оценок класса

По строкам ученики класса, по столбцам задания. По умолчанию открывается класс пользователя.

![Оценки класса](img/lab2/grades.png)

## Разграничение прав

Права проверяются по `user.is_staff` в шаблонах и в представлениях. Учитель видит в меню пункты
«Добавить задание» и «Проверка работ», на странице задания ему доступны кнопки «Изменить» и «Удалить»
и таблица всех сданных работ. Представления создания, изменения и удаления закрыты через
`UserPassesTestMixin`: ученик получает ошибку 403, даже если откроет адрес вручную.

![Задание у учителя](img/lab2/detail_teacher.png)

![Создание задания](img/lab2/create.png)

Оценка выставляется в Django-admin. Ссылка «Оценить» ведёт на страницу работы в админке, а в списке
работ оценку можно менять прямо в таблице (`list_editable`).

![Оценки в админке](img/lab2/admin.png)

## Запуск

```text
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
createdb -U postgres homework_board
python manage.py migrate
python manage.py loaddata demo
python manage.py runserver
```

Параметры подключения к базе указаны в `settings.py`. Фикстура `demo` добавляет учителя
(`teacher` / `teacher12345`) и учеников (`ivanov` / `student12345` и другие).

## Вывод

В ходе работы реализован сайт на Django с базой PostgreSQL: своя модель пользователя, регистрация
и вход, представления на функциях и на классах, формы, пагинация, поиск и фильтрация. Права учителя
и ученика разделены в клиентской части, оценки выставляются через Django-admin.
