# Приложение `conferences`

Веб-приложение для ведения списка научных конференций, регистрации авторов докладов и публикации отзывов.

## Структура модулей

| Файл / каталог | Назначение |
| --- | --- |
| `models.py` | Модели предметной области: `User`, `Topic`, `Conference`, `Participation`, `Review` и ограничения целостности. |
| `validators.py` | Переиспользуемые валидаторы данных (диапазон рейтинга 1–10, проверка порядка дат). |
| `services.py` | Слой бизнес-логики и запросов к ORM: фильтрация, сортировка, агрегация рейтинга, группировка участников, регистрация авторов. |
| `permissions.py` | Проверки прав доступа (`StaffRequiredMixin`, `OwnerOnlyMixin`, хелперы `is_admin` и `reviews_manageable_by`). |
| `forms.py` | ModelForm для создания/редактирования сущностей, `BootstrapMixin` для оформления виджетов и формы-фильтры GET-параметров. |
| `views.py` | Class-Based Views: тонкий слой, связывающий HTTP-запрос с формами, сервисами, правами и шаблонами. |
| `urls.py` | Маршрутизация страниц конференций, регистраций, отзывов и аутентификации. |
| `admin.py` | Настройка Django Admin (кастомный `UserAdmin`, фильтры, `filter_horizontal` для тематик, `list_editable` для результатов). |
| `jinja2/conferences/` | Шаблоны клиентской части на движке Jinja2 (`base.html`, списки, карточка конференции, общие шаблоны форм и подтверждения удаления). |

## Модель данных и связи

- **`User`** (`AbstractUser`) — расширенная учётная запись с полями `organization` и `academic_degree`; подключена через `AUTH_USER_MODEL = "conferences.User"`.
- **`Topic`** — справочник тематик конференций (`name` уникально).
- **`Conference`** — конференция; связана с `Topic` отношением `ManyToMany` (`related_name="conferences"`). В `clean()` проверяется `start_date <= end_date`.
- **`Participation`** — регистрация пользователя (`ForeignKey` на `User`) с докладом на конкретную конференцию (`ForeignKey` на `Conference`), хранит тезисы и статус `result` (`pending` / `recommended` / `not_recommended`). Ограничение `UniqueConstraint(fields=["conference", "user"])` на уровне БД гарантирует не более одной регистрации одного автора на конференцию.
- **`Review`** — отзыв пользователя (`author`) о конференции (`conference`) с датами участия и рейтингом `1..10` (`RATING_VALIDATORS`).

При удалении `Conference` или `User` связанные `Participation` и `Review` удаляются каскадно (`on_delete=CASCADE`).

## Поток обработки запроса

```text
HTTP-запрос
  -> conferences_project/urls.py -> conferences/urls.py
  -> CBV в views.py
       ├─ проверка доступа (LoginRequiredMixin / StaffRequiredMixin / OwnerOnlyMixin)
       ├─ разбор и валидация данных (forms.py; для списков — ConferenceFilter / ParticipantFilter)
       ├─ выборки и операции с БД (services.py -> models.py)
       └─ рендеринг шаблона (jinja2/conferences/*.html через conferences_project/jinja2.py)
```

### Ключевые архитектурные решения

- **Два шаблонизатора**: административная панель использует стандартный `DjangoTemplates`, а пользовательские страницы — `Jinja2` (с зарегистрированными `url()` и фильтром `date`).
- **Разделение прав на сервере**: скрытие кнопок в шаблонах носит интерфейсный характер; фактическая проверка всегда выполняется в `views.py` через `permissions.py`. Для объектов владельца `OwnerOnlyMixin` фильтрует `QuerySet` по текущему пользователю (чужие записи возвращают `404`, не раскрывая факт их существования).
- **Безопасная сортировка и фильтрация**: допустимые ключи сортировки заданы белым списком `SORT_OPTIONS` в `services.py`, а GET-параметры предварительно пропускаются через формы-фильтры, отбрасывающие некорректные значения.
- **Защита от дублей при регистрации**: `register_author()` использует `get_or_create()` в связке с `UniqueConstraint` на `(conference, user)`.
