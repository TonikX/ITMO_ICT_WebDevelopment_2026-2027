# Zoo Management System — Lab 4 Frontend

## Реализовано

- Общий Layout с Sidebar/Header и защищенными маршрутами.
- Dashboard с данными животных из Django API.
- Полный CRUD животных: список, поиск, фильтрация по полу и виду, просмотр, создание, редактирование, удаление.
- Универсальная CRUD-страница для справочников и операционных сущностей.
- CRUD-модули для species, habitat-zones, diet-types, diets, animal-diets, departments, buildings, enclosures, features, enclosure-features, animal-placements, employees, keepers, veterinarians, animal-keepers, animal-veterinarians, bird-wintering, animal-hibernation, organizations, animal-purchases и animal-rentals.
- Аналитическая страница для шести отчетов из Django API. Отчет по животным в том же здании запрашивает ID животного у пользователя.
- Общие функции GET/POST/PATCH/DELETE в `src/api/resources.ts`.

## Запуск

```bash
npm install
npm run build
npm run dev
```

Frontend ожидает API по `VITE_API_BASE_URL` (по умолчанию `http://127.0.0.1:8000`) и пути `/api/...`.

## Важное изменение Backend

Для полноценного PATCH/DELETE пяти связующих сущностей сериализаторы должны отдавать авто-PK `id`: AnimalDiet, EnclosureFeature, AnimalPlacement, AnimalKeeper, AnimalVeterinarian. Точный патч находится в `BACKEND_SERIALIZERS_PATCH.md`. Пока Backend не отдает `id`, кнопки редактирования/удаления для соответствующих записей будут отключены, но список и создание останутся доступны.

## Ограничения, которые нужно проверить с реальным API

- Текущая конфигурация использует имена полей и enum из переданных `serializers.py`/`models.py`.
- Django REST Framework может возвращать массив напрямую или объект пагинации `{ results: [...] }`; оба варианта обрабатываются.
- Успешная сборка не подтверждена в этой среде: установка npm-зависимостей завершилась по таймауту. Выполните `npm install` и `npm run build` в локальном окружении Lab 4.
- Доступ к CRUD endpoint ограничен backend permission `IsZooStaffOrAdmin`; при HTTP 403 проверьте, что вошедший пользователь состоит в группе Staff/Admin.
