import { createRouter, createWebHistory } from "vue-router";
import { useAuthStore } from "../stores/auth";

const routes = [
  {
    path: "/login",
    name: "Login",
    component: () => import("../views/LoginView.vue"),
  },
  {
    path: "/",
    name: "Dashboard",
    component: () => import("../views/DashboardView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/absensi",
    name: "Absensi",
    component: () => import("../views/AbsensiView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/story",
    name: "Story",
    component: () => import("../views/StoryView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/rpp",
    name: "RPP",
    component: () => import("../views/RPPView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/report",
    name: "Report",
    component: () => import("../views/ReportView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/gallery",
    name: "Gallery",
    component: () => import("../views/GalleryView.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/siswa",
    name: "Siswa",
    component: () => import("../views/SiswaView.vue"),
    meta: { requiresAuth: true, requiresAdmin: true },
  },
  {
    path: "/guru",
    name: "Guru",
    component: () => import("../views/GuruView.vue"),
    meta: { requiresAuth: true, requiresAdmin: true },
  },
  {
    path: "/kelas",
    name: "Kelas",
    component: () => import("../views/KelasView.vue"),
    meta: { requiresAuth: true, requiresAdmin: true },
  },
];


const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to, from, next) => {
  const auth = useAuthStore();
  if (to.meta.requiresAuth && !auth.isLoggedIn) {
    next("/login");
  } else if (to.meta.requiresAdmin && !auth.isAdmin) {
    next("/");
  } else if (to.path === "/login" && auth.isLoggedIn) {
    next("/");
  } else {
    next();
  }
});

export default router;
