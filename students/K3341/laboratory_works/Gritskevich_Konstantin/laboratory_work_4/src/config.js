export const days = [
  "Понедельник",
  "Вторник",
  "Среда",
  "Четверг",
  "Пятница",
  "Суббота",
  "Воскресенье",
].map((title, i) => ({ title, value: i + 1 }));
export const methods = { card: "Карта", cash: "Наличные", transfer: "Перевод" };
export const options = (obj) =>
  Object.entries(obj).map(([value, title]) => ({ value, title }));
const person = {
  last_name: "Фамилия",
  first_name: "Имя",
  middle_name: "Отчество",
  sex: "Пол",
  birth_date: "Дата рождения",
  phone: "Телефон",
};
const name = { name: "Название" };
export const pages = {
  appointments: {
    group: "КЛИНИКА",
    title: "Приёмы",
    icon: "calendar-month-outline",
    fields: {
      visited_at: "Дата и время (МСК)",
      patient: "Пациент",
      contract: "Договор врача",
      cabinet: "Кабинет",
      diagnosis: "Диагноз",
      patient_condition: "Состояние пациента",
      recommendations: "Рекомендации",
    },
    columns: ["visited_at", "patient", "doctor", "cabinet", "total_cost", "payment"],
  },
  patients: {
    title: "Пациенты",
    icon: "account-group-outline",
    fields: {
      ...person,
      card_number: "Номер карты",
      card_opened_on: "Открытие карты",
      address: "Адрес",
      passport_number: "Паспорт",
    },
    columns: ["full_name", "card_number", "birth_date", "phone"],
  },
  doctors: {
    title: "Врачи",
    icon: "stethoscope",
    fields: { ...person, education: "Образование" },
    columns: ["full_name", "phone", "education"],
  },
  contracts: {
    title: "Договоры",
    icon: "file-document-outline",
    fields: {
      contract_number: "Номер договора",
      doctor: "Врач",
      specialty: "Специальность",
      signed_on: "Подписан",
      starts_on: "Начало",
      ends_on: "Окончание",
      terms: "Условия",
    },
    columns: ["contract_number", "doctor", "specialty", "starts_on", "ends_on"],
  },
  schedules: {
    title: "Графики",
    icon: "clock-outline",
    fields: {
      doctor: "Врач",
      weekday: "День недели",
      starts_at: "Начало",
      ends_at: "Окончание",
    },
  },
  services: {
    group: "СПРАВОЧНИКИ",
    title: "Прейскурант",
    icon: "tag-outline",
    fields: {
      code: "Код",
      name: "Услуга",
      category: "Категория",
      current_price: "Цена",
      is_active: "В продаже",
    },
  },
  "service-categories": { title: "Категории услуг", icon: "folder-outline", fields: name },
  cabinets: {
    title: "Кабинеты",
    icon: "door-open",
    fields: {
      number: "Номер",
      department: "Отделение",
      responsible_doctor: "Ответственный врач",
      internal_phone: "Телефон",
      working_hours: "Режим работы",
    },
  },
  departments: { title: "Отделения", icon: "domain", fields: name },
  specializations: { title: "Специальности", icon: "badge-account-outline", fields: name },
  diagnoses: {
    title: "Диагнозы",
    icon: "clipboard-pulse-outline",
    fields: { icd10_code: "МКБ-10", ...name },
  },
  analytics: { group: "ОТЧЁТЫ", title: "Аналитика", icon: "chart-box-outline", fields: {} },
  profile: { title: "Профиль", icon: "account-circle-outline", fields: {} },
};
export const links = {
  patient: "patients",
  doctor: "doctors",
  responsible_doctor: "doctors",
  specialty: "specializations",
  contract: "contracts",
  cabinet: "cabinets",
  diagnosis: "diagnoses",
  category: "service-categories",
  department: "departments",
};
export function type(field) {
  if (field === "visited_at") return "datetime-local";
  if (field.endsWith("_on") || field === "birth_date") return "date";
  if (field.endsWith("_at")) return "time";
  if (field === "current_price") return "number";
  return "text";
}
