import { ref } from "vue";
import { defineStore } from "pinia";

export const useToastStore = defineStore("toast", () => {
  const message = ref("");
  let timerId = null;

  function show(text, durationMs = 3500) {
    message.value = text;
    clearTimeout(timerId);
    timerId = setTimeout(() => {
      message.value = "";
    }, durationMs);
  }

  return { message, show };
});
