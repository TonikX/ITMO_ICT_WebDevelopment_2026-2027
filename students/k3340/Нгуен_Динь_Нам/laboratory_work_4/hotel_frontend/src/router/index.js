import { createRouter, createWebHistory } from "vue-router";
import { auth } from "../services/api";
import HomeView from "../views/HomeView.vue";
import LoginView from "../views/LoginView.vue";
import RegisterView from "../views/RegisterView.vue";
import ProfileView from "../views/ProfileView.vue";
import RoomsView from "../views/RoomsView.vue";
import RoomDetailView from "../views/RoomDetailView.vue";
import StaysView from "../views/StaysView.vue";
import ClientsView from "../views/ClientsView.vue";
import EmployeesView from "../views/EmployeesView.vue";
import CleaningScheduleView from "../views/CleaningScheduleView.vue";
import AnalyticsView from "../views/AnalyticsView.vue";
import ReportsView from "../views/ReportsView.vue";

const router = createRouter({
  history: createWebHistory(),

  routes: [
    {
      path: "/",
      component: HomeView,
      meta: { requiresAuth: true },
    },
    {
      path: "/login",
      component: LoginView,
    },
    {
      path: "/register",
      component: RegisterView,
    },
    {
      path: "/:pathMatch(.*)*",
      redirect: "/",
    },
    {
      path: "/profile",
      component: ProfileView,
      meta: { requiresAuth: true },
    },
    {
      path: "/rooms",
      component: RoomsView,
      meta: { requiresAuth: true },
    },
    {
      path: "/rooms/:id",
      component: RoomDetailView,
      meta: { requiresAuth: true },
    },
    {
      path: "/stays",
      component: StaysView,
      meta: { requiresAuth: true },
    },
    {
      path: "/clients",
      component: ClientsView,
      meta: { requiresAuth: true },
    },
    {
      path: "/employees",
      component: EmployeesView,
      meta: { requiresAuth: true },
    },
    {
      path: "/cleaning-schedules",
      component: CleaningScheduleView,
      meta: { requiresAuth: true },
    },
    {
      path: "/analytics",
      component: AnalyticsView,
      meta: { requiresAuth: true },
    },
    {
      path: "/reports",
      component: ReportsView,
      meta: { requiresAuth: true },
    },
  ],
});

router.beforeEach((to) => {
  if (to.meta.requiresAuth && !auth.token) {
    return "/login";
  }

  if (["/login", "/register"].includes(to.path) && auth.token) {
    return "/";
  }
});

export default router;
