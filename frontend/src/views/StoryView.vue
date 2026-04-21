<template>
  <div class="max-w-5xl mx-auto px-4 py-8">
    <div class="flex items-center justify-between mb-6 flex-wrap gap-4">
      <div>
        <h1 class="text-2xl font-extrabold text-gray-800">📖 Story Learning</h1>
        <p class="text-gray-500 text-sm mt-1">Catatan harian kegiatan belajar kelas</p>
      </div>
      <button @click="openForm()" class="btn-primary">+ Tambah Catatan</button>
    </div>

    <!-- Panel Statistik -->
    <div v-if="stats" class="card mb-6 border-2 border-amber-100">
      <div class="flex items-center justify-between mb-4 flex-wrap gap-2">
        <h2 class="font-bold text-gray-700">📊 Statistik Kategori</h2>
        <div v-if="stats.kategori_dominan" class="flex items-center gap-2">
          <span class="text-sm text-gray-500">Kategori Dominan:</span>
          <span :class="getBadgeColor(stats.kategori_dominan)" class="text-sm font-bold px-3 py-1 rounded-full">
            🏆 {{ stats.kategori_dominan }}
          </span>
        </div>
      </div>
      <div class="space-y-3">
        <div v-for="s in stats.stats" :key="s.kategori">
          <div class="flex items-center justify-between text-sm mb-1">
            <span :class="getBadgeColor(s.kategori)" class="px-2 py-0.5 rounded-full text-xs font-semibold">{{ s.kategori }}</span>
            <span class="text-gray-600 font-medium">{{ s.frekuensi }}x &nbsp;({{ s.persen }}%)</span>
          </div>
          <div class="w-full bg-gray-100 rounded-full h-2.5">
            <div
              :class="getBarColor(s.kategori)"
              class="h-2.5 rounded-full transition-all duration-500"
              :style="{ width: s.persen + '%' }"
            ></div>
          </div>
        </div>
        <p class="text-xs text-gray-400 text-right mt-1">Total: {{ stats.total }} catatan</p>
      </div>
    </div>

    <!-- Filter Kategori -->
    <div class="flex gap-2 flex-wrap mb-4">
      <button
        @click="filterKategori = ''; loadStories()"
        :class="filterKategori === '' ? 'btn-primary' : 'btn-outline'"
        class="text-sm py-1.5 px-3"
      >Semua</button>
      <button
        v-for="k in KATEGORI" :key="k"
        @click="filterKategori = k; loadStories()"
        :class="filterKategori === k ? 'ring-2 ring-amber-500 ' + getBadgeColor(k) : 'bg-gray-100 text-gray-600 hover:bg-gray-200'"
        class="text-sm py-1.5 px-3 rounded-lg font-medium transition-all"
      >{{ k }}</button>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="text-center py-12 text-gray-400">
      <div class="text-4xl mb-2">⏳</div><p>Memuat catatan...</p>
    </div>

    <!-- Kosong -->
    <div v-else-if="stories.length === 0" class="card text-center py-16 text-gray-400">
      <div class="text-5xl mb-3">📖</div>
      <p class="font-medium">Belum ada catatan</p>
      <p class="text-sm mt-1">Klik "+ Tambah Catatan" untuk memulai</p>
    </div>

    <!-- Daftar Story -->
    <div v-else class="space-y-4">
      <div v-for="s in stories" :key="s.id" class="card hover:shadow-lg transition-all hover:-translate-y-0.5">
        <div class="flex items-start justify-between gap-3 mb-3">
          <div class="flex items-center gap-2 flex-wrap">
            <span :class="getBadgeColor(s.kategori)" class="text-xs font-bold px-2.5 py-1 rounded-full">{{ s.kategori }}</span>
            <span class="text-sm text-gray-400">{{ formatDate(s.date) }}</span>
          </div>
          <div class="flex gap-2 shrink-0">
            <button @click="openForm(s)" class="text-xs btn-outline py-1 px-3">Edit</button>
            <button @click="hapusStory(s.id)" class="text-xs btn-danger py-1 px-3">Hapus</button>
          </div>
        </div>
        <h3 class="font-bold text-gray-800 text-lg mb-2">{{ s.judul }}</h3>
        <p class="text-gray-600 text-sm leading-relaxed whitespace-pre-line">{{ s.isi }}</p>
      </div>
    </div>

    <!-- Modal Form -->
    <div v-if="showModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-lg p-6 max-h-[90vh] overflow-y-auto">
        <h2 class="font-bold text-lg text-gray-800 mb-4">{{ editingId ? '✏️ Edit Catatan' : '➕ Catatan Baru' }}</h2>
        <form @submit.prevent="submitStory" class="space-y-4">
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">Tanggal</label>
              <input v-model="form.date" type="date" class="input-field" required />
            </div>
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">Kategori</label>
              <select v-model="form.kategori" class="input-field" required>
                <option value="">-- Pilih --</option>
                <option v-for="k in KATEGORI" :key="k" :value="k">{{ k }}</option>
              </select>
            </div>
          </div>
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Judul Kegiatan</label>
            <input v-model="form.judul" type="text" placeholder="Contoh: Bermain warna dengan cat jari" class="input-field" required />
          </div>
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Isi Catatan</label>
            <textarea v-model="form.isi" rows="5" placeholder="Ceritakan kegiatan belajar hari ini secara detail..." class="input-field resize-none" required></textarea>
          </div>
          <div class="flex gap-3 pt-1">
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
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API = 'http://localhost:8000'
const KATEGORI = ['Kognitif', 'Bahasa', 'Motorik', 'Sosial-Emosional', 'Seni']

const stories = ref([])
const stats = ref(null)
const loading = ref(true)
const showModal = ref(false)
const editingId = ref(null)
const saving = ref(false)
const filterKategori = ref('')

const form = ref({ date: new Date().toISOString().split('T')[0], judul: '', isi: '', kategori: '' })

const BADGE_COLORS = {
  'Kognitif': 'bg-blue-100 text-blue-700',
  'Bahasa': 'bg-purple-100 text-purple-700',
  'Motorik': 'bg-emerald-100 text-emerald-700',
  'Sosial-Emosional': 'bg-pink-100 text-pink-700',
  'Seni': 'bg-amber-100 text-amber-700',
}
const BAR_COLORS = {
  'Kognitif': 'bg-blue-400',
  'Bahasa': 'bg-purple-400',
  'Motorik': 'bg-emerald-400',
  'Sosial-Emosional': 'bg-pink-400',
  'Seni': 'bg-amber-400',
}

function getBadgeColor(k) { return BADGE_COLORS[k] || 'bg-gray-100 text-gray-600' }
function getBarColor(k) { return BAR_COLORS[k] || 'bg-gray-400' }
function formatDate(d) {
  return new Date(d + 'T00:00:00').toLocaleDateString('id-ID', { weekday: 'short', day: 'numeric', month: 'long', year: 'numeric' })
}

function openForm(s = null) {
  if (s) {
    editingId.value = s.id
    form.value = { date: s.date, judul: s.judul, isi: s.isi, kategori: s.kategori }
  } else {
    editingId.value = null
    form.value = { date: new Date().toISOString().split('T')[0], judul: '', isi: '', kategori: '' }
  }
  showModal.value = true
}

function closeModal() { showModal.value = false; editingId.value = null }

async function loadStories() {
  loading.value = true
  try {
    const url = filterKategori.value
      ? `${API}/api/story/?kategori=${encodeURIComponent(filterKategori.value)}`
      : `${API}/api/story/`
    const [storiesRes, statsRes] = await Promise.all([
      axios.get(url),
      axios.get(`${API}/api/story/stats`)
    ])
    stories.value = storiesRes.data
    stats.value = statsRes.data
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function submitStory() {
  saving.value = true
  try {
    if (editingId.value) {
      await axios.put(`${API}/api/story/${editingId.value}`, form.value)
    } else {
      await axios.post(`${API}/api/story/`, form.value)
    }
    await loadStories()
    closeModal()
  } catch (e) {
    console.error(e)
  } finally {
    saving.value = false
  }
}

async function hapusStory(id) {
  if (!confirm('Hapus catatan ini?')) return
  try {
    await axios.delete(`${API}/api/story/${id}`)
    await loadStories()
  } catch (e) {
    console.error(e)
  }
}

onMounted(loadStories)
</script>
