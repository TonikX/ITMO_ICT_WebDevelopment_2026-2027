import { ref, computed, toRaw, watch } from "vue";
import { api } from "../api";
import { pages } from "../config";
import { key, local } from "../format";
import { useFeedback } from "./useFeedback";
export function useEditor(page, load) {
  const { run, notice } = useFeedback();
  const dialog = ref(false),
    draft = ref({}),
    original = ref(null),
    method = ref("card");
  const fields = computed(() => pages[page.value].fields);
  const id = computed(() => (original.value ? key(original.value) : null));
  const visit = computed(() => page.value === "appointments");
  const locked = computed(() => !!draft.value.payment);
  const history = ref([]);
  const changed = ref(false);

  async function edit(row) {
    if (visit.value) {
      await load(
        "patients",
        "contracts",
        "specializations",
        "cabinets",
        "diagnoses",
        "services",
      );
    }
    if (row && page.value === "patients") {
      history.value = await api("/api/appointments/?patient=" + row.id);
    }
    if (row && page.value === "doctors") {
      await load("specializations");
      row = await api("/api/doctors/" + row.id + "/");
    }
    original.value = row;
    draft.value = row ? structuredClone(toRaw(row)) : {};
    if (visit.value) {
      draft.value.visited_at = local(row?.visited_at ?? Date.now());
      draft.value.appointment_services ??= [];
      method.value = "card";
    }
    if (!row && page.value === "patients")
      draft.value.card_opened_on = local(Date.now()).slice(0, 10);
    if (!row && page.value === "services") draft.value.is_active = true;
    changed.value = false;
    dialog.value = true;
  }

  // При замене карточки объект меняется целиком, при вводе — его поля.
  watch(
    draft,
    (current, previous) => {
      if (current === previous) changed.value = true;
    },
    { deep: true },
  );

  function save() {
    const data = {};
    for (const field of Object.keys(fields.value)) data[field] = draft.value[field];
    if (page.value === "contracts" && !data.ends_on) data.ends_on = null;
    if (visit.value) {
      data.appointment_services = draft.value.appointment_services;
      // Не обнуляем секунды при изменении только услуг или описания.
      if (id.value && data.visited_at === local(original.value.visited_at))
        delete data.visited_at;
    }
    submit(id.value ? "PATCH" : "POST", data, "Сохранено");
  }

  function remove() {
    if (confirm("Удалить запись?")) submit("DELETE", undefined, "Запись удалена");
  }

  function pay() {
    submit(
      "POST",
      {
        appointment: id.value,
        method: method.value,
        expected_total: original.value.total_cost,
      },
      "Приём оплачен",
      "/api/payments/",
    );
  }

  function submit(httpMethod, data, message, path) {
    const section = page.value;
    const suffix = id.value ? encodeURIComponent(id.value) + "/" : "";
    run(async () => {
      await api(path || "/api/" + section + "/" + suffix, httpMethod, data);
      dialog.value = false;
      notice.value = message;
      await load(section);
    });
  }

  return {
    dialog,
    draft,
    original,
    method,
    fields,
    id,
    visit,
    locked,
    history,
    changed,
    edit,
    save,
    remove,
    pay,
  };
}
