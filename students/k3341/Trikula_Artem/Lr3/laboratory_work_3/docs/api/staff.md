# Персонал и экипажи

Назначение сотрудника на рейс требует членства в экипаже, указанном у рейса. При изменении трудоустройства поле `company` текущего профиля сотрудника пересчитывается автоматически. Паспорт, выбранный для сотрудника, должен принадлежать этому сотруднику.

Пути указаны относительно `/api/airport/`. Для коллекции доступны `GET` и `POST`, для карточки — `GET`, `PUT`, `PATCH` и `DELETE`. Статусы и формат ошибок описаны в разделе [Общие правила](index.md).

| Ресурс | Коллекция | Карточка | Обязательные поля JSON для POST и PUT |
|---|---|---|---|
| Сотрудники | `employees/` | `employees/{employee_id}/` | `full_name`, `age`, `education`, `experience_months` |
| Паспорта сотрудников | `employee-passports/` | `employee-passports/{passport_id}/` | `employee`, `series`, `number`, `issued_on`, `issued_by` |
| Трудоустройства | `employments/` | `employments/{employee_id}/{company_id}/{hired_on}/` | `employee`, `company`, `hired_on` |
| Должности | `job-positions/` | `job-positions/{position_id}/` | `name`, `description`, `required_education`, `base_rate` |
| Назначения на должности | `employee-positions/` | `employee-positions/{employee_id}/{position_id}/{started_on}/` | `employee`, `position`, `started_on` |
| Экипажи | `crews/` | `crews/{crew_id}/` | `name` |
| Участники экипажа | `crew-members/` | `crew-members/{crew_id}/{employee_id}/` | `crew`, `employee`, `crew_role` |
| Назначения в экипаж рейса | `flight-crew/` | `flight-crew/{flight_id}/{employee_id}/` | `flight`, `employee` |

??? example "POST /api/airport/employees/"

    ```json
    {
      "full_name": "Анна Демонстрационная",
      "age": 34,
      "education": "Высшее",
      "experience_months": 96
    }
    ```

??? example "POST /api/airport/employee-passports/"

    ```json
    {
      "employee": 9001,
      "series": "90",
      "number": "900103",
      "issued_on": "2024-01-15",
      "issued_by": "Учебный отдел"
    }
    ```

??? example "POST /api/airport/employments/"

    ```json
    {
      "employee": 9002,
      "company": 9001,
      "hired_on": "2024-01-15"
    }
    ```

??? example "POST /api/airport/job-positions/"

    ```json
    {
      "name": "Пилот учебного рейса",
      "description": "Управление самолётом",
      "required_education": "Высшее",
      "base_rate": "75000.00"
    }
    ```

??? example "POST /api/airport/employee-positions/"

    ```json
    {
      "employee": 9002,
      "position": 9001,
      "started_on": "2024-01-15"
    }
    ```

??? example "POST /api/airport/crews/"

    ```json
    {
      "name": "Учебный экипаж"
    }
    ```

??? example "POST /api/airport/crew-members/"

    ```json
    {
      "crew": 9001,
      "employee": 9002,
      "crew_role": "captain"
    }
    ```

??? example "POST /api/airport/flight-crew/"

    ```json
    {
      "flight": "DEMO-102",
      "employee": 9003,
      "crew": 9001
    }
    ```

Связанные [модели](../source/models.md) и [сериализаторы](../source/serializers.md).
