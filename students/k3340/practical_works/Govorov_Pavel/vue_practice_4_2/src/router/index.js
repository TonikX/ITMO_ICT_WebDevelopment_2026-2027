import { createRouter, createWebHistory } from "vue-router";
import Hello from "../components/Hello.vue";
import AnimalsView from "../views/AnimalsView.vue";

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", redirect: "/animals" },
    { path: "/hi", component: Hello },
    { path: "/animals", component: AnimalsView },
  ],
});
