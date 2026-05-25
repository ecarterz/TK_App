<template>
  <div class="max-w-5xl mx-auto px-4 py-8">

    <div class="flex items-center justify-between mb-6 flex-wrap gap-4">
      <div>
        <h1 class="text-2xl font-extrabold text-gray-800">👩‍🏫 Kelola Data Guru</h1>
        <p class="text-gray-500 text-sm mt-1">Tambah, edit, dan hapus data guru</p>
      </div>
      <button @click="openForm()" class="btn-primary">+ Tambah Guru</button>
    </div>

    <!-- Stats -->
    <div class="grid grid-cols-2 sm:grid-cols-3 gap-4 mb-6">
      <div class="card text-center py-4">
        <p class="text-3xl font-black text-amber-600">{{ guruList.length }}</p>
        <p class="text-xs text-gray-400 mt-1 font-medium">Total Guru</p>
      </div>
      <div class="card text-center py-4">
        <p class="text-3xl font-black text-blue-600">{{ countByJabatan('Wali Kelas') }}</p>
        <p class="text-xs text-gray-400 mt-1 font-medium">Wali Kelas</p>
      </div>
      <div class="card text-center py-4">
        <p class="text-3xl font-black text-emerald-600">{{ countByJabatan('Guru Bantu') }}</p>
        <p class="text-xs text-gray-400 mt-1 font-medium">Guru Bantu</p>
      </div>
    </div>

    <!-- Loading / Kosong / Tabel -->
    <div v-if="loading" class="text-center py-12 text-gray-400">
      <div class="text-4xl mb-2">⏳</div><p>Memuat data guru...</p>
    </div>
    <div v-else-if="guruList.length === 0" class="card text-center py-16 text-gray-400">
      <div class="text-5xl mb-3">👩‍🏫</div>
      <p class="font-medium">Belum ada data guru</p>
      <p class="text-sm mt-1">Klik "+ Tambah Guru" untuk memulai</p>
    </div>
    <div v-else class="card">
      <div class="flex items-center justify-between mb-4 flex-wrap gap-2">
        <p class="text-sm text-gray-500"><span class="font-bold text-gray-700">{{ guruList.length }}</span> guru terdaftar</p>
        <input v-model="search" type="text" placeholder="Cari nama guru..." class="input-field max-w-xs text-sm" />
      </div>
      <div class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead>
            <tr class="border-b border-gray-100 bg-gray-50">
              <th class="text-left py-3 px-3 font-semibold text-gray-600">No</th>
              <th class="text-left py-3 px-3 font-semibold text-gray-600">Nama Guru</th>
              <th class="text-left py-3 px-3 font-semibold text-gray-600 hidden sm:table-cell">Email</th>
              <th class="text-left py-3 px-3 font-semibold text-gray-600 hidden md:table-cell">No HP</th>
              <th class="text-left py-3 px-3 font-semibold text-gray-600">Jabatan</th>
              <th class="text-left py-3 px-3 font-semibold text-gray-600 hidden lg:table-cell">Kelas Ajar</th>
              <th class="text-left py-3 px-3 font-semibold text-gray-600">Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(g, idx) in filteredGuru" :key="g.id" class="border-b border-gray-50 hover:bg-amber-50 transition-colors">
              <td class="py-3 px-3 text-gray-400">{{ idx + 1 }}</td>
              <td class="py-3 px-3 font-semibold text-gray-800">{{ g.name }}</td>
              <td class="py-3 px-3 text-gray-500 hidden sm:table-cell text-xs">{{ g.email }}</td>
              <td class="py-3 px-3 text-gray-500 hidden md:table-cell">{{ g.no_hp || '-' }}</td>
              <td class="py-3 px-3">
                <span class="text-xs font-semibold px-2 py-1 rounded-full"
                  :class="g.jabatan === 'Wali Kelas' ? 'bg-blue-100 text-blue-700' : g.jabatan === 'Guru Bantu' ? 'bg-emerald-100 text-emerald-700' : 'bg-gray-100 text-gray-600'">
                  {{ g.jabatan || 'Guru' }}
                </span>
              </td>
              <td class="py-3 px-3 text-gray-500 hidden lg:table-cell">
                <span v-if="g.kelas_ajar" class="bg-amber-50 text-amber-700 text-xs px-2 py-0.5 rounded">{{ g.kelas_ajar }}</span>
                <span v-else class="text-gray-300">-</span>
              </td>
              <td class="py-3 px-3">
                <div class="flex gap-2">
                  <button @click="openForm(g)" class="text-xs btn-outline py-1 px-3">Edit</button>
                  <button @click="hapusGuru(g.id)" class="text-xs btn-danger py-1 px-3">Hapus</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Modal Form -->
    <div v-if="showModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4 overflow-y-auto">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-md p-6 my-4">
        <h2 class="font-bold text-lg text-gray-800 mb-4">
          {{ editingId ? '✏️ Edit Data Guru' : '➕ Tambah Guru Baru' }}
        </h2>
        <form @submit.prevent="submitForm" class="space-y-3">
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Nama Lengkap <span class="text-red-400">*</span></label>
            <input v-model="form.name" type="text" placeholder="Nama guru" class="input-field" required />
          </div>
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Email <span class="text-red-400">*</span></label>
            <input v-model="form.email" type="email" placeholder="email@sekolah.id" class="input-field" required />
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">No HP</label>
              <input v-model="form.no_hp" type="tel" placeholder="08xx-xxxx" class="input-field" />
            </div>
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">Jabatan</label>
              <select v-model="form.jabatan" class="input-field">
                <option value="">-- Pilih --</option>
                <option value="Wali Kelas">Wali Kelas</option>
                <option value="Guru Bantu">Guru Bantu</option>
                <option value="Guru Agama">Guru Agama</option>
                <option value="Guru Seni">Guru Seni</option>
                <option value="Guru Olahraga">Guru Olahraga</option>
                <option value="Kepala Sekolah">Kepala Sekolah</option>
              </select>
            </div>
          </div>
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Kelas yang Diajar</label>
            <select v-model="form.kelas_ajar" class="input-field">
              <option value="">-- Pilih kelas --</option>
              <option v-for="k in kelasList" :key="k.id" :value="k.nama_kelas">{{ k.nama_kelas }}</option>
              <option value="Semua Kelas">Semua Kelas</option>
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
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const API = 'http://localhost:8000'
const guruList = ref([])
const kelasList = ref([])
const loading = ref(true)
const saving = ref(false)
const showModal = ref(false)
const editingId = ref(null)
const search = ref('')

const EMPTY_FORM = () => ({ name: '', email: '', no_hp: '', jabatan: '', kelas_ajar: '' })
const form = ref(EMPTY_FORM())

const filteredGuru = computed(() =>
  search.value
    ? guruList.value.filter(g => g.name.toLowerCase().includes(search.value.toLowerCase()) || g.email.toLowerCase().includes(search.value.toLowerCase()))
    : guruList.value
)

function countByJabatan(j) {
  return guruList.value.filter(g => g.jabatan === j).length
}

function openForm(g = null) {
  if (g) {
    editingId.value = g.id
    form.value = { name: g.name, email: g.email, no_hp: g.no_hp || '', jabatan: g.jabatan || '', kelas_ajar: g.kelas_ajar || '' }
  } else {
    editingId.value = null
    form.value = EMPTY_FORM()
  }
  showModal.value = true
}
function closeModal() { showModal.value = false; editingId.value = null }

async function loadData() {
  loading.value = true
  try {
    const [guruRes, kelasRes] = await Promise.all([
      axios.get(`${API}/api/guru/`),
      axios.get(`${API}/api/kelas/`),
    ])
    guruList.value = guruRes.data
    kelasList.value = kelasRes.data
  } catch (e) { console.error(e) } finally { loading.value = false }
}

async function submitForm() {
  saving.value = true
  try {
    const payload = { ...form.value, no_hp: form.value.no_hp || null, jabatan: form.value.jabatan || null, kelas_ajar: form.value.kelas_ajar || null }
    if (editingId.value) {
      await axios.put(`${API}/api/guru/${editingId.value}`, payload)
    } else {
      await axios.post(`${API}/api/guru/`, payload)
    }
    await loadData()
    closeModal()
  } catch (e) {
    console.error(e)
    alert(e.response?.data?.detail || 'Gagal menyimpan data guru.')
  } finally { saving.value = false }
}

async function hapusGuru(id) {
  if (!confirm('Hapus data guru ini?')) return
  try {
    await axios.delete(`${API}/api/guru/${id}`)
    await loadData()
  } catch (e) { console.error(e) }
}

onMounted(loadData)
</script>
