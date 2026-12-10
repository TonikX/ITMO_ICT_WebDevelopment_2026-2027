# Практическая работа 2.2

## Задание 1. Связь многие-ко-многим

Связь между автомобилем и владельцем уже была сделана через промежуточную модель `Ownership` (см. практику 2.1). Так как у владения есть дата начала и дата окончания, автоматическая промежуточная таблица не подходит, поэтому используется `through='Ownership'`. Записи о владении создаются явно, через `Ownership.objects.create(...)` или через инлайн в админке.

## Задание 2. Вывод данных

### Все владельцы (FBV)

```python
def owner_list(request):
    context = {}
    context['owners'] = CarOwner.objects.all().order_by('last_name')
    return render(request, 'owner_list.html', context)
```

Шаблон `owner_list.html` выводит таблицу владельцев, фамилия является ссылкой на страницу владельца.

![Список владельцев](img/p2_owners.png)

### Автомобили (CBV)

Список, детальная страница и обновление сделаны на generic-классах:

```python
class CarListView(ListView):
    model = Car
    template_name = 'project_first_app/car_list.html'


class CarDetailView(DetailView):
    model = Car
    template_name = 'project_first_app/car_detail.html'


class CarUpdateView(UpdateView):
    model = Car
    form_class = CarForm
    template_name = 'project_first_app/car_form.html'
    success_url = reverse_lazy('car_list')
```

Маршруты:

```python
path('cars/', views.CarListView.as_view(), name='car_list'),
path('car/<int:pk>/', views.CarDetailView.as_view(), name='car_detail'),
path('car/<int:pk>/update/', views.CarUpdateView.as_view(), name='car_update'),
```

На детальной странице выводится история владения машиной (`object.ownership_set.all`).

![Список автомобилей](img/p2_cars.png)

![Автомобиль](img/p2_car_detail.png)

## Задание 3. Формы

### Форма владельца (FBV)

После практики 2.3 владелец стал пользователем, поэтому форма наследуется от `UserCreationForm` (в ней сразу есть пароль и его подтверждение):

```python
class OwnerForm(UserCreationForm):
    class Meta:
        model = CarOwner
        fields = ['username', 'last_name', 'first_name', 'birth_date',
                  'passport_number', 'home_address', 'nationality']
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
        }
```

```python
def owner_create(request):
    if request.method == 'POST':
        form = OwnerForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('owner_list')
    else:
        form = OwnerForm()
    return render(request, 'owner_form.html', {'form': form})
```

Через эту форму добавил ещё трёх владельцев.

![Форма владельца](img/p2_owner_form.png)

### Создание, обновление и удаление автомобиля (CBV)

```python
class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ['number', 'brand', 'model', 'color']


class CarCreateView(CreateView):
    model = Car
    form_class = CarForm
    template_name = 'project_first_app/car_form.html'
    success_url = reverse_lazy('car_list')


class CarDeleteView(DeleteView):
    model = Car
    template_name = 'project_first_app/car_confirm_delete.html'
    success_url = reverse_lazy('car_list')
```

Для создания и обновления используется один шаблон `car_form.html`, заголовок меняется в зависимости от того, есть ли `object`. Через форму добавлено ещё три автомобиля.

![Удаление автомобиля](img/p2_car_delete.png)
