<script setup>
import { toRef } from "vue";
import { pages, type, methods, options } from "../config";
import { date, money } from "../format";
import { useFeedback } from "../composables/useFeedback";
import { useEditor } from "../composables/useEditor";
import VisitServices from "./VisitServices.vue";

const props = defineProps({ page: String, records: Object });
defineEmits(["openVisit"]);
const { busy } = useFeedback();
const { db, load, choices, title, display } = props.records;
const {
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
} = useEditor(toRef(props, "page"), load);
defineExpose({ edit });
</script>

<template>
  <v-dialog v-model="dialog" max-width="790" scrollable>
    <v-card rounded="xl" v-if="dialog">
      <v-card-title class="d-flex align-center pa-5">
        {{ pages[page].title }} · {{ id ? "Карточка" : "Новая запись" }}
        <v-spacer />
        <v-btn variant="text" icon="mdi-close" @click="dialog = false" />
      </v-card-title>
      <v-card-text>
        <div class="grid">
          <template v-for="(label, k) in fields" :key="k">
            <v-switch
              v-if="k === 'is_active'"
              color="primary"
              label="В действующем прейскуранте"
              v-model="draft[k]"
              hide-details
            />
            <v-autocomplete
              v-else-if="choices(k)"
              :items="choices(k)"
              :label="label"
              v-model="draft[k]"
              :disabled="locked || (!!id && page === 'schedules')"
              :class="{ wide: k === 'contract' }"
            />
            <v-text-field
              v-else
              v-model="draft[k]"
              :label="label"
              :type="type(k)"
              :step="k === 'current_price' ? '0.01' : undefined"
              :disabled="locked || (!!id && k === 'icd10_code')"
            />
          </template>
        </div>
        <template v-if="page === 'patients' && id">
          <h3>История приёмов</h3>
          <p v-if="!history.length">Приёмов пока нет</p>
          <v-list-item
            v-for="v in history"
            :title="date(v.visited_at) + ' · ' + display(v, 'doctor')"
            :subtitle="v.diagnosis_name + ' · ' + money(v.total_cost)"
            append-icon="mdi-chevron-right"
            @click="
              dialog = false;
              $emit('openVisit', v);
            "
          />
        </template>
        <template v-if="page === 'doctors' && id">
          <h3>Договоры и график</h3>
          <p v-for="r in draft.contracts">
            {{ title("contracts", r) }} · {{ date(r.starts_on) }} —
            {{ date(r.ends_on) }}
          </p>
          <p v-for="r in draft.schedules">
            {{ display(r, "weekday") }} · {{ display(r, "starts_at") }} –
            {{ display(r, "ends_at") }}
          </p>
        </template>
        <template v-if="visit">
          <VisitServices
            v-model="draft.appointment_services"
            :services="db.services"
            :original="original?.appointment_services"
            :locked="locked"
          />
          <v-alert v-if="locked" type="success" variant="tonal">
            Оплачено · {{ methods[draft.payment.method] }} ·
            {{ date(draft.payment.paid_at) }}
          </v-alert>
          <p v-else-if="id && changed">Сохраните изменения перед оплатой.</p>
          <div class="tools" v-else-if="id">
            <v-select v-model="method" label="Способ оплаты" :items="options(methods)" />
            <v-btn variant="tonal" color="primary" :disabled="busy" @click="pay">
              Оплатить {{ money(original.total_cost) }}
            </v-btn>
          </div>
        </template>
      </v-card-text>
      <v-card-actions v-if="!locked" class="pa-5">
        <v-btn v-if="id" color="error" @click="remove" :disabled="busy">Удалить</v-btn>
        <v-spacer />
        <v-btn
          color="primary"
          variant="flat"
          :loading="busy"
          @click="save()"
          :disabled="visit && !draft.appointment_services.length"
        >
          Сохранить
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>
