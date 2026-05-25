<template>
  <div class="min-h-screen">
    <!-- Navbar -->
    <nav
      v-if="auth.isLoggedIn"
      class="bg-white shadow-sm border-b border-amber-100 sticky top-0 z-50"
    >
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between items-center h-16">
          <!-- Logo -->
          <div class="flex items-center gap-3">
            <div
              class="w-10 h-10 bg-amber-400 rounded-xl flex items-center justify-center text-xl shadow-sm"
            >
              🏫
            </div>
            <div>
              <h1 class="text-lg font-extrabold text-amber-700 leading-tight">
                Aplikasi TK
              </h1>
              <p class="text-xs text-gray-400 leading-tight">
                Manajemen Sekolah
              </p>
            </div>
          </div>

          <!-- Menu Desktop -->
          <div class="hidden md:flex items-center gap-1">
            <router-link to="/" class="nav-link" active-class="nav-link-active"
              >🏠 Dashboard</router-link
            >
            <router-link
              to="/absensi"
              class="nav-link"
              active-class="nav-link-active"
              >📅 Absensi</router-link
            >
            <router-link
              to="/story"
              class="nav-link"
              active-class="nav-link-active"
              >📖 Story</router-link
            >
            <router-link to="/rpp" class="nav-link" active-class="nav-link-active">📋 RPP Mingguan</router-link>
            <router-link to="/report" class="nav-link" active-class="nav-link-active">📊 Report</router-link>
            <router-link to="/gallery" class="nav-link" active-class="nav-link-active">📸 Galeri</router-link>
            <router-link v-if="auth.isAdmin" to="/siswa" class="nav-link" active-class="nav-link-active">👥 Siswa</router-link>
            <router-link v-if="auth.isAdmin" to="/guru" class="nav-link" active-class="nav-link-active">👩‍🏫 Guru</router-link>
            <router-link v-if="auth.isAdmin" to="/kelas" class="nav-link" active-class="nav-link-active">🏫 Kelas</router-link>
          </div>

          <!-- User + Logout -->
          <div class="flex items-center gap-3">
            <div class="text-right hidden sm:block">
              <p class="text-sm font-semibold text-gray-700">
                {{ auth.user?.name }}
              </p>
              <p class="text-xs text-amber-600 capitalize font-medium">
                {{ auth.user?.role }}
              </p>
            </div>
            <button @click="logout" class="btn-danger text-sm py-1.5 px-3">
              Keluar
            </button>
          </div>
        </div>

        <!-- Mobile menu -->
        <div class="md:hidden pb-3 flex flex-wrap gap-1">
          <router-link
            to="/"
            class="nav-link text-sm"
            active-class="nav-link-active"
            >🏠</router-link
          >
          <router-link
            to="/absensi"
            class="nav-link text-sm"
            active-class="nav-link-active"
            >📅 Absensi</router-link
          >
          <router-link
            to="/story"
            class="nav-link text-sm"
            active-class="nav-link-active"
            >📖 Story</router-link
          >
          <router-link to="/rpp" class="nav-link text-sm" active-class="nav-link-active">📋 RPP</router-link>
          <router-link to="/report" class="nav-link text-sm" active-class="nav-link-active">📊 Report</router-link>
          <router-link to="/gallery" class="nav-link text-sm" active-class="nav-link-active">📸 Galeri</router-link>
          <router-link v-if="auth.isAdmin" to="/siswa" class="nav-link text-sm" active-class="nav-link-active">👥 Siswa</router-link>
          <router-link v-if="auth.isAdmin" to="/guru" class="nav-link text-sm" active-class="nav-link-active">👩‍🏫 Guru</router-link>
          <router-link v-if="auth.isAdmin" to="/kelas" class="nav-link text-sm" active-class="nav-link-active">🏫 Kelas</router-link>
        </div>
      </div>
    </nav>

    <!-- Page content -->
    <router-view />
  </div>
</template>

<script setup>
import { useAuthStore } from "./stores/auth";
import { useRouter } from "vue-router";

const auth = useAuthStore();
const router = useRouter();

function logout() {
  auth.logout();
  router.push("/login");
}
</script>

<style>
.nav-link {
  @apply px-3 py-2 rounded-lg text-gray-600 hover:bg-amber-50 hover:text-amber-700 font-medium transition-all duration-150;
}
.nav-link-active {
  @apply bg-amber-100 text-amber-700 font-semibold;
}
</style>
