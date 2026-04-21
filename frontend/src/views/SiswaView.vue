<template>
  <div class="max-w-5xl mx-auto px-4 py-8">
    <div class="flex items-center justify-between mb-6 flex-wrap gap-4">
      <div>
        <h1 class="text-2xl font-extrabold text-gray-800">👥 Kelola Data Siswa</h1>
        <p class="text-gray-500 text-sm mt-1">Tambah, edit, dan hapus data siswa</p>
      </div>
      <button @click="openForm()" class="btn-primary">+ Tambah Siswa</button>
    </div>

    <!-- Modal Form -->
    <div v-if="showModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-md p-6">
        <h2 class="font-bold text-lg text-gray-800 mb-4">{{ editingId ? '✏️ Edit Siswa' : '➕ Tambah Siswa Baru' }}</h2>
        <form @submit.prevent="submitForm" class="space-y-4">
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Nama Lengkap</label>
            <input v-model="form.name" type="text" placeholder="Nama siswa" class="input-field" required />
          </div>
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Tanggal Lahir</label>
            <input v-model="form.birth_date" type="date" class="input-field" required />
          </div>
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Kelas</label>
            <select v-model="form.kelas" class="input-field" required>
              <option value="">-- Pilih kelas --</option>
              <option value="TK A">TK A</option>
              <option value="TK B">TK B</option>
            </select>
          </div>
          <div class="flex gap-3 pt-2">
            <button type="submit" :disabled="saving" class="btn-primary flex-1">
              {{ saving ? 'Menyimpan...' : (editingId ? 'Update' : 'Simpan') }}
            </button>
            <button type="button" @click="closeModal" class="btn-outline flex-1">Batal</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="text-center py-12 text-gray-400">
      <div class="text-4xl mb-2">⏳</div>
      <p>Memuat data...</p>
    </div>

    <!-- Kosong -->
    <div v-else-if="siswaList.length === 0" class="card text-center py-16 text-gray-400">
      <div class="text-5xl mb-3">👶</div>
      <p class="font-medium">Belum ada data siswa</p>
      <p class="text-sm mt-1">Klik "Tambah Siswa" untuk memulai</p>
    </div>

    <!-- Tabel Siswa -->
    <div v-else class="card">
      <div class="flex items-center justify-between mb-4">
        <p class="text-sm text-gray-500">Total: <span class="font-bold text-gray-700">{{ siswaList.length }}</span> siswa</p>
        <input v-model="search" type="text" placeholder="Cari nama..." class="input-field max-w-xs text-sm" />
      </div>
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead>
            <tr class="border-b border-gray-100">
              <th class="text-left py-3 px-3 text-sm font-semibold text-gray-600">No</th>
              <th class="text-left py-3 px-3 text-sm font-semibold text-gray-600">Nama</th>
              <th class="text-left py-3 px-3 text-sm font-semibold text-gray-600">Tanggal Lahir</th>
              <th class="text-left py-3 px-3 text-sm font-semibold text-gray-600">Kelas</th>
              <th class="text-left py-3 px-3 text-sm font-semibold text-gray-600">Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(s, idx) in filteredSiswa" :key="s.id" class="border-b border-gray-50 hover:bg-amber-50 transition-colors">
              <td class="py-3 px-3 text-sm text-gray-400">{{ idx + 1 }}</td>
              <td class="py-3 px-3 font-semibold text-gray-800">{{ s.name }}</td>
              <td class="py-3 px-3 text-sm text-gray-500">{{ formatDate(s.birth_date) }}</td>
              <td class="py-3 px-3">
                <span class="bg-amber-100 text-amber-700 text-xs font-semibold px-2 py-1 rounded-full">{{ s.kelas }}</span>
              </td>
              <td class="py-3 px-3">
                <div class="flex gap-2">
                  <button @click="openForm(s)" class="text-xs btn-outline py-1 px-3">Edit</button>
                  <button @click="hapusSiswa(s.id)" class="text-xs btn-danger py-1 px-3">Hapus</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const API = 'http://localhost:8000'
const siswaList = ref([])
const loading = ref(true)
const saving = ref(false)
const showModal = ref(false)
const editingId = ref(null)
const search = ref('')

const form = ref({ name: '', birth_date: '', kelas: '' })

const filteredSiswa = computed(() =>
  siswaList.value.filter(s => s.name.toLowerCase().includes(search.value.toLowerCase()))
)

function formatDate(d) {
  if (!d) return '-'
  return new Date(d + 'T00:00:00').toLocaleDateString('id-ID', { day: 'numeric', month: 'long', year: 'numeric' })
}

function openForm(siswa = null) {
  if (siswa) {
    editingId.value = siswa.id
    form.value = { name: siswa.name, birth_date: siswa.birth_date, kelas: siswa.kelas }
  } else {
    editingId.value = null
    form.value = { name: '', birth_date: '', kelas: '' }
  }
  showModal.value = true
}

function closeModal() {
  showModal.value = false
  editingId.value = null
}

async function loadSiswa() {
  loading.value = true
  try {
    const res = await axios.get(`${API}/api/students/`)
    siswaList.value = res.data
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      await axios.put(`${API}/api/students/${editingId.value}`, form.value)
    } else {
      await axios.post(`${API}/api/students/`, form.value)
    }
    await loadSiswa()
    closeModal()
  } catch (e) {
    console.error(e)
  } finally {
    saving.value = false
  }
}

async function hapusSiswa(id) {
  if (!confirm('Hapus siswa ini? Data absensi dan raportnya juga akan terhapus.')) return
  try {
    await axios.delete(`${API}/api/students/${id}`)
    siswaList.value = siswaList.value.filter(s => s.id !== id)
  } catch (e) {
    console.error(e)
  }
}

onMounted(loadSiswa)
</script>
