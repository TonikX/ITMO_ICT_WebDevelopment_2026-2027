import { createRouter, createWebHistory } from "vue-router";
import { useAuthStore } from "@/stores/auth";
import LoginView from "@/views/LoginView.vue";
import RegisterView from "@/views/RegisterView.vue";
import ProfileView from "@/views/ProfileView.vue";
import ClientModelsView from "@/views/ClientModelsView.vue";
import ClientOrdersView from "@/views/ClientOrdersView.vue";
import ClientOrderDetailView from "@/views/ClientOrderDetailView.vue";
import OrderEditorView from "@/views/OrderEditorView.vue";
import OperatorConsoleView from "@/views/OperatorConsoleView.vue";
import OperatorCatalogView from "@/views/OperatorCatalogView.vue";
import OperatorReportsView from "@/views/OperatorReportsView.vue";

const routes = [
  {
    path: "/",
    name: "root",
    redirect: () => {
      const auth = useAuthStore();
      if (!auth.isAuthenticated) return "/login";
      return auth.homeRoute;
    },
  },
  {
    path: "/login",
    name: "login",
    component: LoginView,
    meta: { guestOnly: true, title: "Вход" },
  },
  {
    path: "/register",
    name: "register",
    component: RegisterView,
    meta: { guestOnly: true, title: "Регистрация" },
  },
  {
    path: "/profile",
    name: "profile",
    component: ProfileView,
    meta: { requiresAuth: true, title: "Профиль" },
  },
  {
    path: "/orders",
    name: "client-orders",
    component: ClientOrdersView,
    meta: { requiresAuth: true, role: "client", title: "Мои заказы" },
  },
  {
    path: "/orders/new",
    name: "client-order-create",
    component: OrderEditorView,
    meta: { requiresAuth: true, role: "client", title: "Новый заказ" },
  },
  {
    path: "/orders/:id/edit",
    name: "client-order-edit",
    component: OrderEditorView,
    meta: { requiresAuth: true, role: "client", title: "Редактирование заказа" },
  },
  {
    path: "/orders/:id",
    name: "client-order-detail",
    component: ClientOrderDetailView,
    meta: { requiresAuth: true, role: "client", title: "Карточка заказа" },
  },
  {
    path: "/models",
    name: "client-models",
    component: ClientModelsView,
    meta: { requiresAuth: true, role: "client", title: "Мои 3D-модели" },
  },
  {
    path: "/operator",
    name: "operator-console",
    component: OperatorConsoleView,
    meta: { requiresAuth: true, role: "operator", title: "Цех 3D-печати" },
  },
  {
    path: "/operator/catalog",
    name: "operator-catalog",
    component: OperatorCatalogView,
    meta: { requiresAuth: true, role: "operator", title: "Принтеры и материалы" },
  },
  {
    path: "/operator/reports",
    name: "operator-reports",
    component: OperatorReportsView,
    meta: { requiresAuth: true, role: "operator", title: "Отчёты за период" },
  },
  {
    path: "/:pathMatch(.*)*",
    redirect: "/",
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach(async (to) => {
  const auth = useAuthStore();
  if (!auth.initialized) {
    await auth.init();
  }
  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return { name: "login", query: { next: to.fullPath } };
  }
  if (to.meta.guestOnly && auth.isAuthenticated) {
    return auth.homeRoute;
  }
  if (to.meta.role === "operator" && !auth.isOperator) {
    return "/orders";
  }
  if (to.meta.role === "client" && auth.isOperator) {
    return "/operator";
  }
  return true;
});

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} | PrintStudio` : "PrintStudio";
});

export default router;
