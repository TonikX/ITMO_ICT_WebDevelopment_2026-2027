import { reactive } from "vue";
import { api } from "../api";
import { days, options, links, type } from "../config";
import { key, money, date } from "../format";
// Для таблицы нужны только сам раздел и подписи к его внешним ключам.
const related = {
  appointments: ["doctors"],
  contracts: ["doctors", "specializations"],
  schedules: ["doctors"],
  services: ["service-categories"],
  cabinets: ["departments", "doctors"],
};

export function useRecords() {
  const db = reactive({});
  async function load(...sections) {
    await Promise.all(
      sections.map(async (section) => {
        db[section] = await api("/api/" + section + "/");
      }),
    );
  }

  const find = (p, k) => db[p]?.find((r) => key(r) === k);
  function title(p, r) {
    if (!r) return "—";
    if (p === "contracts")
      return [
        r.contract_number,
        find("doctors", r.doctor)?.full_name,
        find("specializations", r.specialty)?.name,
      ].join(" · ");
    if (p === "patients") return r.full_name + " · " + r.card_number;
    if (p === "diagnoses") return r.icd10_code + " · " + r.name;

    return r.full_name || r.number || r.name;
  }
  function choices(k) {
    if (k === "sex") return options({ M: "Мужской", F: "Женский" });
    if (k === "weekday") return days;
    const p = links[k];
    if (p) return db[p]?.map((r) => ({ value: key(r), title: title(p, r) })) || [];
  }
  function display(r, k) {
    if (k === "patient") return r.patient_name + " · " + r.card_number;
    if (k === "doctor" && r.doctor_name) return r.doctor_name;
    if (k === "cabinet") return r.cabinet_number;
    if (k === "payment") return r.payment ? "Оплачен" : "К оплате";
    if (k === "is_active") return r[k] ? "Действует" : "В архиве";
    if (["total_cost", "current_price"].includes(k)) return money(r[k]);
    if (["date", "datetime-local"].includes(type(k))) return date(r[k]);
    if (type(k) === "time") return r[k]?.slice(0, 5);
    if (links[k]) return title(links[k], find(links[k], r[k]));
    return choices(k)?.find((o) => o.value === r[k])?.title ?? r[k] ?? "—";
  }

  async function loadPage(section) {
    if (section === "analytics") await load("doctors");
    else if (section !== "profile") await load(section, ...(related[section] || []));
  }
  return { db, load, loadPage, choices, display, title };
}
