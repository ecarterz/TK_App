<template>
  <div class="max-w-7xl mx-auto px-4 py-8">
    <!-- Header -->
    <div class="mb-8">
      <h1 class="text-3xl font-extrabold text-gray-800">
        Selamat datang, <span class="text-amber-600">{{ auth.user?.name }}</span
        >! 👋
      </h1>
      <p class="text-gray-500 mt-1">
        {{ today }} · Role:
        <span class="capitalize font-semibold text-amber-600">{{
          auth.user?.role
        }}</span>
      </p>
    </div>

    <!-- Stats Cards -->
    <div class="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-8">
      <div class="card flex items-center gap-3">
        <div
          class="w-12 h-12 bg-amber-100 rounded-2xl flex items-center justify-center text-2xl"
        >
          👥
        </div>
        <div>
          <p class="text-xs text-gray-500 font-medium">Total Siswa</p>
          <p class="text-2xl font-extrabold text-amber-600">
            {{ stats.totalSiswa }}
          </p>
        </div>
      </div>
      <div class="card flex items-center gap-3">
        <div
          class="w-12 h-12 bg-emerald-100 rounded-2xl flex items-center justify-center text-2xl"
        >
          ✅
        </div>
        <div>
          <p class="text-xs text-gray-500 font-medium">Hadir Hari Ini</p>
          <p class="text-2xl font-extrabold text-emerald-600">
            {{ stats.hadirHariIni }}
          </p>
        </div>
      </div>
      <div class="card flex items-center gap-3">
        <div
          class="w-12 h-12 bg-purple-100 rounded-2xl flex items-center justify-center text-2xl"
        >
          📖
        </div>
        <div>
          <p class="text-xs text-gray-500 font-medium">Story Learning</p>
          <p class="text-2xl font-extrabold text-purple-600">
            {{ stats.totalStory }}
          </p>
        </div>
      </div>
      <div class="card flex items-center gap-3">
        <div
          class="w-12 h-12 bg-blue-100 rounded-2xl flex items-center justify-center text-2xl"
        >
          📋
        </div>
        <div>
          <p class="text-xs text-gray-500 font-medium">RPP Tercatat</p>
          <p class="text-2xl font-extrabold text-blue-600">{{ stats.totalRPP }}</p>
        </div>
      </div>
      <div class="card flex items-center gap-3">
        <div class="w-12 h-12 bg-pink-100 rounded-2xl flex items-center justify-center text-2xl">📸</div>
        <div>
          <p class="text-xs text-gray-500 font-medium">Foto Galeri</p>
          <p class="text-2xl font-extrabold text-pink-600">{{ stats.totalGaleri }}</p>
        </div>
      </div>
      <div class="card flex items-center gap-3 border-l-4 border-purple-400">
        <div class="w-12 h-12 bg-purple-100 rounded-2xl flex items-center justify-center text-2xl">🧩</div>
        <div>
          <p class="text-xs text-gray-500 font-medium">Siswa Inklusi</p>
          <p class="text-2xl font-extrabold text-purple-600">{{ stats.totalInklusi }}</p>
        </div>
      </div>
    </div>

    <!-- Menu Cepat -->
    <h2 class="text-xl font-bold text-gray-700 mb-4">Menu Cepat</h2>
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
      <router-link
        to="/absensi"
        class="card hover:shadow-lg transition-all hover:-translate-y-1 cursor-pointer group"
      >
        <div class="text-4xl mb-3">📅</div>
        <h3
          class="font-bold text-gray-800 group-hover:text-amber-600 transition-colors"
        >
          Absensi Harian
        </h3>
        <p class="text-sm text-gray-500 mt-1">
          Input kehadiran & rekap persentase siswa
        </p>
      </router-link>

      <router-link
        to="/story"
        class="card hover:shadow-lg transition-all hover:-translate-y-1 cursor-pointer group"
      >
        <div class="text-4xl mb-3">📖</div>
        <h3
          class="font-bold text-gray-800 group-hover:text-amber-600 transition-colors"
        >
          Story Learning
        </h3>
        <p class="text-sm text-gray-500 mt-1">
          Catatan harian kegiatan belajar kelas
        </p>
      </router-link>

      <router-link
        to="/rpp"
        class="card hover:shadow-lg transition-all hover:-translate-y-1 cursor-pointer group"
      >
        <div class="text-4xl mb-3">📋</div>
        <h3
          class="font-bold text-gray-800 group-hover:text-amber-600 transition-colors"
        >
          RPP Mingguan
        </h3>
        <p class="text-sm text-gray-500 mt-1">Jurnal rencana kegiatan guru</p>
      </router-link>

      <router-link to="/gallery" class="card hover:shadow-lg transition-all hover:-translate-y-1 cursor-pointer group">
        <div class="text-4xl mb-3">📸</div>
        <h3 class="font-bold text-gray-800 group-hover:text-amber-600 transition-colors">Galeri Kegiatan</h3>
        <p class="text-sm text-gray-500 mt-1">Foto dokumentasi kegiatan kelas</p>
      </router-link>
      <router-link v-if="auth.isAdmin" to="/siswa" class="card hover:shadow-lg transition-all hover:-translate-y-1 cursor-pointer group">
        <div class="text-4xl mb-3">👥</div>
        <h3 class="font-bold text-gray-800 group-hover:text-amber-600 transition-colors">Kelola Siswa</h3>
        <p class="text-sm text-gray-500 mt-1">Tambah, edit, hapus data siswa</p>
      </router-link>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import axios from "axios";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const today = new Date().toLocaleDateString("id-ID", {
  weekday: "long",
  year: "numeric",
  month: "long",
  day: "numeric",
});
const todayStr = new Date().toISOString().split("T")[0];

const stats = ref({
  totalSiswa: 0,
  hadirHariIni: 0,
  totalStory: 0,
  totalRPP: 0,
  totalGaleri: 0,
  totalInklusi: 0,
});

onMounted(async () => {
  try {
    const [siswaRes, absensiRes, storyRes, rppRes, galleryRes, inklusiRes] = await Promise.all([
      axios.get("http://localhost:8000/api/students/"),
      axios.get(`http://localhost:8000/api/attendance/?date=${todayStr}`),
      axios.get("http://localhost:8000/api/story/"),
      axios.get("http://localhost:8000/api/rpp/"),
      axios.get("http://localhost:8000/api/gallery/"),
      axios.get("http://localhost:8000/api/students/inklusi/stats"),
    ]);
    stats.value.totalSiswa = siswaRes.data.length;
    stats.value.hadirHariIni = absensiRes.data.filter((a) => a.status === "Hadir").length;
    stats.value.totalStory = storyRes.data.length;
    stats.value.totalRPP = rppRes.data.length;
    stats.value.totalGaleri = galleryRes.data.length;
    stats.value.totalInklusi = inklusiRes.data.total_inklusi;
  } catch (e) {
    console.error("Gagal memuat data dashboard", e);
  }
});
</script>
