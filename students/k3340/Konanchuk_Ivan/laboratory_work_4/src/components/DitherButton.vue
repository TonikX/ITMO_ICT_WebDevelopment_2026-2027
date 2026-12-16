<script setup>
import { computed } from "vue";

const props = defineProps({
  variant: {
    type: String,
    default: "primary", // primary | finish | assign | outline | danger
  },
  icon: {
    type: String,
    default: "", // play | check | plus
  },
  type: {
    type: String,
    default: "button",
  },
  disabled: {
    type: Boolean,
    default: false,
  },
  loading: {
    type: Boolean,
    default: false,
  },
});

const buttonClass = computed(() => {
  const list = [];
  if (props.variant === "danger") {
    list.push("outline", "danger");
  } else {
    list.push(props.variant);
  }
  if (props.icon) {
    list.push(`icon-${props.icon}`);
  }
  return list;
});
</script>

<template>
  <button :type="type" :class="buttonClass" :disabled="disabled || loading">
    <slot />
  </button>
</template>
