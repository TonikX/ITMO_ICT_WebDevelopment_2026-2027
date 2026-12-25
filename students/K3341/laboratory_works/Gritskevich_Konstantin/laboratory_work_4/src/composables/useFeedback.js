import { ref, provide, inject } from "vue";
const feedbackKey = Symbol("feedback");
export function provideFeedback() {
  const busy = ref(false),
    error = ref(""),
    notice = ref("");
  async function run(action) {
    if (busy.value) return;
    busy.value = true;
    error.value = "";
    try {
      return await action();
    } catch (e) {
      error.value = e.message;
    } finally {
      busy.value = false;
    }
  }

  const feedback = { busy, error, notice, run };
  provide(feedbackKey, feedback);
  return feedback;
}
export function useFeedback() {
  return inject(feedbackKey);
}
