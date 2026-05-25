<template>
  <div class="max-w-5xl mx-auto px-4 py-8">

    <div class="flex items-center justify-between mb-6 flex-wrap gap-4">
      <div>
        <h1 class="text-2xl font-extrabold text-gray-800">🏫 Kelola Kelas</h1>
        <p class="text-gray-500 text-sm mt-1">Data kelas yang tersedia di sekolah</p>
      </div>
      <button @click="openForm()" class="btn-primary">+ Tambah Kelas</button>
    </div>

    <!-- Loading / Kosong -->
    <div v-if="loading" class="text-center py-12 text-gray-400">
      <div class="text-4xl mb-2">⏳</div><p>Memuat data kelas...</p>
    </div>
    <div v-else-if="kelasList.length === 0" class="card text-center py-16 text-gray-400">
      <div class="text-5xl mb-3">🏫</div>
      <p class="font-medium">Belum ada data kelas</p>
      <p class="text-sm mt-1">Contoh: TK A - Melati, TK B - Mawar, TK B - Anggrek</p>
      <button @click="seedDefaultKelas" class="btn-outline mt-4 text-sm">+ Buat Kelas Default</button>
    </div>

    <!-- Grid Kelas -->
    <div v-else>
      <!-- Summary Stats -->
      <div class="grid grid-cols-3 gap-4 mb-6">
        <div class="card text-center py-4">
          <p class="text-3xl font-black text-amber-600">{{ kelasList.length }}</p>
          <p class="text-xs text-gray-400 mt-1 font-medium">Total Kelas</p>
        </div>
        <div class="card text-center py-4">
          <p class="text-3xl font-black text-blue-600">{{ countByTingkat('TK A') }}</p>
          <p class="text-xs text-gray-400 mt-1 font-medium">TK A</p>
        </div>
        <div class="card text-center py-4">
          <p class="text-3xl font-black text-emerald-600">{{ countByTingkat('TK B') }}</p>
          <p class="text-xs text-gray-400 mt-1 font-medium">TK B</p>
        </div>
      </div>

      <!-- Kelas Cards -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        <div v-for="k in kelasList" :key="k.id"
          class="card border border-gray-100 hover:shadow-md transition-all hover:-translate-y-0.5">
          <!-- Badge Tingkat -->
          <div class="flex items-start justify-between mb-3">
            <div>
              <span class="text-xs font-bold px-2 py-0.5 rounded-full"
                :class="k.tingkat === 'TK A' ? 'bg-blue-100 text-blue-700' : 'bg-emerald-100 text-emerald-700'">
                {{ k.tingkat }}
              </span>
              <h3 class="font-extrabold text-gray-800 mt-1 text-lg">{{ k.nama_kelas }}</h3>
            </div>
            <div class="text-right">
              <span class="text-2xl font-black text-amber-600">{{ k.jumlah_siswa }}</span>
              <p class="text-xs text-gray-400">siswa</p>
            </div>
          </div>
          <!-- Detail -->
          <div class="space-y-1 text-sm text-gray-500 mb-4">
            <p v-if="k.wali_kelas"><span class="font-semibold text-gray-600">Wali Kelas:</span> {{ k.wali_kelas }}</p>
            <p v-if="k.tahun_ajaran"><span class="font-semibold text-gray-600">Tahun Ajaran:</span> {{ k.tahun_ajaran }}</p>
            <p v-if="!k.wali_kelas && !k.tahun_ajaran" class="italic text-gray-300 text-xs">Belum ada detail tambahan</p>
          </div>
          <!-- Aksi -->
          <div class="flex gap-2">
            <button @click="openForm(k)" class="btn-outline text-xs flex-1 py-1.5">Edit</button>
            <button @click="hapusKelas(k.id)" class="btn-danger text-xs py-1.5 px-3">Hapus</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Modal Form -->
    <div v-if="showModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-md p-6">
        <h2 class="font-bold text-lg text-gray-800 mb-4">
          {{ editingId ? '✏️ Edit Kelas' : '➕ Tambah Kelas Baru' }}
        </h2>
        <form @submit.prevent="submitForm" class="space-y-3">
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Nama Kelas <span class="text-red-400">*</span></label>
            <input v-model="form.nama_kelas" type="text" placeholder="Contoh: TK B - Mawar" class="input-field" required />
            <p class="text-xs text-gray-400 mt-1">Format: [Tingkat] - [Nama Bunga/Hewan]</p>
          </div>
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Tingkat <span class="text-red-400">*</span></label>
            <select v-model="form.tingkat" class="input-field" required>
              <option value="">-- Pilih --</option>
              <option value="TK A">TK A (4-5 tahun)</option>
              <option value="TK B">TK B (5-6 tahun)</option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Wali Kelas</label>
            <input v-model="form.wali_kelas" type="text" placeholder="Nama wali kelas" class="input-field" />
          </div>
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Tahun Ajaran</label>
            <input v-model="form.tahun_ajaran" type="text" placeholder="Contoh: 2024/2025" class="input-field" />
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
const kelasList = ref([])
const loading = ref(true)
const saving = ref(false)
const showModal = ref(false)
const editingId = ref(null)

const EMPTY_FORM = () => ({ nama_kelas: '', tingkat: '', wali_kelas: '', tahun_ajaran: '' })
const form = ref(EMPTY_FORM())

function countByTingkat(t) {
  return kelasList.value.filter(k => k.tingkat === t).length
}

function openForm(k = null) {
  if (k) {
    editingId.value = k.id
    form.value = { nama_kelas: k.nama_kelas, tingkat: k.tingkat, wali_kelas: k.wali_kelas || '', tahun_ajaran: k.tahun_ajaran || '' }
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
    const res = await axios.get(`${API}/api/kelas/`)
    kelasList.value = res.data
  } catch (e) { console.error(e) } finally { loading.value = false }
}

async function submitForm() {
  saving.value = true
  try {
    const payload = {
      nama_kelas: form.value.nama_kelas,
      tingkat: form.value.tingkat,
      wali_kelas: form.value.wali_kelas || null,
      tahun_ajaran: form.value.tahun_ajaran || null,
    }
    if (editingId.value) {
      await axios.put(`${API}/api/kelas/${editingId.value}`, payload)
    } else {
      await axios.post(`${API}/api/kelas/`, payload)
    }
    await loadData()
    closeModal()
  } catch (e) {
    console.error(e)
    alert(e.response?.data?.detail || 'Gagal menyimpan data kelas.')
  } finally { saving.value = false }
}

async function hapusKelas(id) {
  if (!confirm('Hapus kelas ini? Siswa yang terdaftar tidak akan terhapus.')) return
  try {
    await axios.delete(`${API}/api/kelas/${id}`)
    await loadData()
  } catch (e) { console.error(e) }
}

// Seed 3 kelas default sesuai contoh di PDF
async function seedDefaultKelas() {
  const defaults = [
    { nama_kelas: 'TK A - Melati',  tingkat: 'TK A', wali_kelas: null, tahun_ajaran: '2024/2025' },
    { nama_kelas: 'TK B - Mawar',   tingkat: 'TK B', wali_kelas: null, tahun_ajaran: '2024/2025' },
    { nama_kelas: 'TK B - Anggrek', tingkat: 'TK B', wali_kelas: null, tahun_ajaran: '2024/2025' },
  ]
  for (const d of defaults) {
    try { await axios.post(`${API}/api/kelas/`, d) } catch {}
  }
  await loadData()
}

onMounted(loadData)
</script>
