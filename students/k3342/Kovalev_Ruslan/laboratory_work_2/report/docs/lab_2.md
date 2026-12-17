# Лабораторная работа 2. Вариант 5 - Список научных конференций

## Описание проекта

Сделал сайт `conference_site` (приложение `conferences`) на Django с базой PostgreSQL (`conferences_db`). Внешний вид оформил через Bootstrap 5.

Что умеет сайт:

- Регистрация, вход и выход пользователей.
- Список конференций с поиском (по названию, городу и описанию), фильтром по тематике и пагинацией по 4 карточки на страницу.
- Страница отдельной конференции со всеми полями: тематики, место, даты, описание конференции и площадки, условия участия.
- Запись авторов на выступления с темой и аннотацией доклада, плюс редактирование и удаление своих заявок.
- Отзывы к конференциям с датами проведения, текстом, рейтингом от 1 до 10 и привязкой к пользователю.
- Общая таблица всех участников по конференциям с поиском, фильтрами по конференции и статусу публикации и пагинацией.
- Выставление результата выступления (рекомендован к публикации или нет) через Django Admin и прямо из таблицы участников на сайте.
- Разделение прав на клиенте через `is_staff` / `is_superuser`: обычный пользователь видит только просмотр и свои заявки, а админ может добавлять, редактировать и удалять конференции, а также менять статусы докладов прямо в таблице.

## Модели данных (`conferences/models.py`)

Всего 4 таблицы:

- `Topic` - тематики конференций.
- `Conference` - сами конференции (связаны с `Topic` через M2M).
- `Registration` - заявки авторов на доклады и результат выступления.
- `Review` - отзывы с датами и оценкой 1-10.

```python
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Topic(models.Model):
    name = models.CharField('Тематика', max_length=100, unique=True)

    class Meta:
        verbose_name = 'Тематика'
        verbose_name_plural = 'Тематики'
        ordering = ['name']

    def __str__(self):
        return self.name


class Conference(models.Model):
    title = models.CharField('Название конференции', max_length=200)
    topics = models.ManyToManyField(Topic, verbose_name='Тематики', related_name='conferences')
    location = models.CharField('Место проведения', max_length=200)
    start_date = models.DateField('Дата начала')
    end_date = models.DateField('Дата окончания')
    description = models.TextField('Описание конференции')
    location_description = models.TextField('Описание места проведения')
    participation_terms = models.TextField('Условия участия')

    class Meta:
        verbose_name = 'Конференция'
        verbose_name_plural = 'Конференции'
        ordering = ['start_date']

    def __str__(self):
        return self.title


class Registration(models.Model):
    STATUS_CHOICES = (
        ('pending', 'На рассмотрении'),
        ('recommended', 'Рекомендован к публикации'),
        ('not_recommended', 'Не рекомендован к публикации'),
    )

    conference = models.ForeignKey(
        Conference,
        on_delete=models.CASCADE,
        related_name='registrations',
        verbose_name='Конференция',
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='registrations',
        verbose_name='Автор',
    )
    talk_title = models.CharField('Тема доклада', max_length=250)
    abstract = models.TextField('Аннотация выступления')
    publication_status = models.CharField(
        'Результат выступления',
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
    )
    created_at = models.DateTimeField('Дата регистрации', auto_now_add=True)

    class Meta:
        verbose_name = 'Регистрация на выступление'
        verbose_name_plural = 'Регистрации на выступления'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.author.username} - {self.talk_title}'


class Review(models.Model):
    conference = models.ForeignKey(
        Conference,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Конференция',
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='Комментатор',
    )
    conference_start_date = models.DateField('Дата начала конференции')
    conference_end_date = models.DateField('Дата окончания конференции')
    text = models.TextField('Текст комментария')
    rating = models.PositiveSmallIntegerField(
        'Рейтинг (1-10)',
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.author.username} - {self.conference.title} ({self.rating}/10)'
```

## Маршруты (`conferences/urls.py`)

| URL | Что делает | Кто имеет доступ |
| :--- | :--- | :--- |
| `/` | Список конференций, поиск, фильтр, пагинация | Все |
| `/conference/<pk>/` | Информация о конференции, участники и отзывы | Все (отзыв только после входа) |
| `/conference/create/`, `/<pk>/edit/`, `/<pk>/delete/` | Создание, правка и удаление конференций | Админ (`is_staff`) |
| `/conference/<conference_id>/register/` | Запись на выступление | Авторизованные |
| `/my-registrations/` | Список своих заявок | Авторизованные |
| `/registration/<pk>/edit/`, `/<pk>/delete/` | Редактирование и удаление заявки | Автор заявки или админ |
| `/participants/` | Таблица всех участников с фильтрами и пагинацией | Все |
| `/registration/<pk>/status/` | Смена статуса выступления прямо из таблицы | Админ (`is_staff`) |
| `/register/`, `/login/`, `/logout/` | Регистрация, вход и выход | Все |

## Скриншоты интерфейса

### Заполнение конференций через Django Admin

![Конференции в админке](img/lab2/lab2_screen_1_meetups.png)

### Регистрация нового пользователя

![После регистрации](img/lab2/lab2_screen_2_after_registration.png)

### Главная страница, пагинация и фильтрация

Обычный пользователь видит карточки, фильтр по тематикам, поиск и переключение страниц. Админских кнопок нет.

![Список конференций](img/lab2/lab2_screen_3_list_of_conference_user.png)

![Проверка фильтрации](img/lab2/lab2_screen_4_check_filter.png)

### Свои заявки и отзывы к конференции

![Мои регистрации](img/lab2/lab2_screen_5_list_of_registrations.png)

![Страница конференции и отзыв](img/lab2/lab2_screen_6_review.png)

### Таблица участников и разделение прав

Так таблицу видит обычный пользователь:

![Таблица участников для пользователя](img/lab2/lab2_screen_7_list_of_participants_from_user_view.png)

Смена статуса публикации через Django Admin и вид той же таблицы под админом (появляется колонка управления и ссылки на добавление конференций в шапке):

![Смена статуса в админке](img/lab2/lab2_screen_8_change_status.png)

![Таблица участников для админа](img/lab2/lab2_screen_9_list_of_participants_from_admin_view.png)

## Итог

Сделал учебный проект из практик 2.1-2.3 и основной сайт по 5 варианту на Django с PostgreSQL. Работают регистрация, подача и редактирование докладов, отзывы, поиск с фильтрацией, пагинация и разделение прав админа и пользователя на клиенте.