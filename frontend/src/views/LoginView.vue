<template>
  <div class="min-h-screen bg-gradient-to-br from-amber-400 via-orange-300 to-yellow-200 flex items-center justify-center p-4">
    <div class="w-full max-w-md">
      <!-- Header -->
      <div class="text-center mb-8">
        <div class="w-20 h-20 bg-white rounded-3xl flex items-center justify-center text-4xl shadow-xl mx-auto mb-4 animate-bounce">
          🏫
        </div>
        <h1 class="text-3xl font-extrabold text-white drop-shadow-md">TK App</h1>
        <p class="text-amber-100 font-medium mt-1">Sistem Manajemen Sekolah TK</p>
      </div>

      <!-- Card Login -->
      <div class="bg-white rounded-3xl shadow-2xl p-8">
        <h2 class="text-xl font-bold text-gray-800 mb-6 text-center">Masuk ke Sistem</h2>

        <form @submit.prevent="handleLogin" class="space-y-4">
          <!-- Pilih Role -->
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-2">Masuk sebagai</label>
            <div class="grid grid-cols-2 gap-3">
              <button
                type="button"
                @click="form.role = 'guru'"
                :class="form.role === 'guru' ? 'ring-2 ring-amber-500 bg-amber-50' : 'bg-gray-50 hover:bg-gray-100'"
                class="p-4 rounded-xl border-2 border-transparent transition-all text-center cursor-pointer"
              >
                <div class="text-2xl mb-1">👩‍🏫</div>
                <div class="text-sm font-semibold text-gray-700">Guru</div>
              </button>
              <button
                type="button"
                @click="form.role = 'admin'"
                :class="form.role === 'admin' ? 'ring-2 ring-amber-500 bg-amber-50' : 'bg-gray-50 hover:bg-gray-100'"
                class="p-4 rounded-xl border-2 border-transparent transition-all text-center cursor-pointer"
              >
                <div class="text-2xl mb-1">👨‍💼</div>
                <div class="text-sm font-semibold text-gray-700">Admin</div>
              </button>
            </div>
          </div>

          <!-- Nama -->
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Nama</label>
            <input
              v-model="form.name"
              type="text"
              placeholder="Masukkan nama Anda"
              class="input-field"
              required
            />
          </div>

          <!-- Password -->
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Password</label>
            <input
              v-model="form.password"
              type="password"
              placeholder="Masukkan password"
              class="input-field"
              required
            />
            <p class="text-xs text-gray-400 mt-1">Demo: Guru = <code>guru123</code> | Admin = <code>admin123</code></p>
          </div>

          <!-- Error -->
          <div v-if="error" class="bg-red-50 border border-red-200 text-red-600 text-sm rounded-lg px-4 py-3">
            {{ error }}
          </div>

          <!-- Submit -->
          <button type="submit" class="btn-primary w-full py-3 text-base mt-2">
            Masuk →
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()

const form = ref({ role: 'guru', name: '', password: '' })
const error = ref('')

const PASSWORDS = { guru: 'guru123', admin: 'admin123' }

function handleLogin() {
  error.value = ''
  if (!form.value.role) {
    error.value = 'Pilih role terlebih dahulu'
    return
  }
  if (form.value.password !== PASSWORDS[form.value.role]) {
    error.value = 'Password salah'
    return
  }
  auth.login(form.value.role, form.value.name)
  router.push('/')
}
</script>
