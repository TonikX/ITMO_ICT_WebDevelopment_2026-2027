export const key = (r) => r.id ?? r.icd10_code ?? [r.doctor, r.weekday].join("-");
export const money = (n) =>
  Number(n).toLocaleString("ru-RU", { style: "currency", currency: "RUB" });
// Для datetime-local нужна строка без смещения в часовом поясе клиники.
export function local(value) {
  // Формат sv-SE даёт YYYY-MM-DD HH:mm:ss.
  const moscow = new Date(value).toLocaleString("sv-SE", { timeZone: "Europe/Moscow" });
  return moscow.slice(0, 16).replace(" ", "T");
}

export function date(value) {
  if (!value) return "—";
  if (value.includes("T")) {
    const [day, time] = local(value).split("T");
    return date(day) + " · " + time;
  }
  return value.split("-").reverse().join(".");
}
