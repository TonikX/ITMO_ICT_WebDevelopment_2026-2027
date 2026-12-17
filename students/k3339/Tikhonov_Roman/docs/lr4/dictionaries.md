# Раздел 2. Справочники

Справочник профессий (название, описание) и справочник уровней
образования (уровень, числовой приоритет для сравнения при подборе).
Для каждого - список, создание, редактирование и удаление.

## Используемые эндпоинты

    GET    /api/professions/       POST /api/professions/
    GET    /api/professions/{id}/  PUT /api/professions/{id}/  DELETE ...
    GET    /api/educations/        POST /api/educations/
    GET    /api/educations/{id}/   PUT /api/educations/{id}/   DELETE ...

## Экраны

Оба справочника построены по эталонному паттерну, который далее
повторяется во всех доменных разделах:

- View (ProfessionsView/EducationsView) - владеет состоянием: список,
  флаг диалога, редактируемая запись; выполняет загрузку и удаление;
- List (ProfessionList/EducationList) - таблица v-table, props items,
  события edit/remove;
- Form (ProfessionForm/EducationForm) - локальный черновик полей,
  синхронизируется watch-ем с prop item, выполняет create/update.

Один диалог обслуживает и создание, и редактирование: item = null
означает создание. Удаление используемой записи отклоняется сервером
(on_delete=PROTECT в моделях ЛР3 даёт 500 ProtectedError); клиент
показывает сообщение "Возможно, она используется".

Ограничение длины полей (maxlength) зеркалирует max_length моделей.

