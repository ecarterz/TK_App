<template>
  <div class="min-h-screen bg-gradient-to-br from-slate-50 via-white to-amber-50">
    <div class="max-w-7xl mx-auto px-4 py-8">

      <!-- ─── Header ─── -->
      <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8">
        <div>
          <h1 class="text-3xl font-extrabold text-gray-900 tracking-tight">📸 Galeri Kegiatan</h1>
          <p class="text-gray-500 mt-1 text-sm">Dokumentasi foto kegiatan kelas TK</p>
        </div>
        <button @click="openUpload" class="btn-primary flex items-center gap-2 self-start sm:self-auto shadow-lg shadow-amber-200">
          <span class="text-lg">+</span> Upload Foto
        </button>
      </div>

      <!-- ─── Stats Bar ─── -->
      <div v-if="stats" class="grid grid-cols-2 sm:grid-cols-6 gap-3 mb-8">
        <div class="sm:col-span-1 bg-white rounded-2xl shadow-sm border border-gray-100 p-4 flex flex-col items-center">
          <p class="text-3xl font-black text-amber-600">{{ stats.total }}</p>
          <p class="text-xs text-gray-400 font-medium mt-0.5">Total Foto</p>
        </div>
        <div v-for="(jumlah, kat) in stats.by_kategori" :key="kat"
          class="bg-white rounded-2xl shadow-sm border border-gray-100 p-4 flex flex-col items-center cursor-pointer transition-all hover:shadow-md hover:-translate-y-0.5"
          :class="activeFilter === kat ? 'ring-2 ring-amber-400 bg-amber-50' : ''"
          @click="toggleFilter(kat)">
          <p class="text-2xl font-black" :class="getKatColor(kat)">{{ jumlah }}</p>
          <p class="text-xs text-gray-400 font-medium mt-0.5">{{ kat }}</p>
          <span :class="getKatBadge(kat)" class="mt-1 text-xs px-1.5 py-0.5 rounded-full font-semibold">{{ getKatIcon(kat) }}</span>
        </div>
      </div>

      <!-- ─── Filter Chips ─── -->
      <div class="flex gap-2 flex-wrap mb-6">
        <button @click="activeFilter = ''; loadGallery()" :class="activeFilter === '' ? 'bg-amber-500 text-white shadow-md' : 'bg-white text-gray-600 hover:bg-gray-50 border border-gray-200'" class="px-4 py-1.5 rounded-full text-sm font-semibold transition-all">
          🖼️ Semua
        </button>
        <button v-for="k in KATEGORI" :key="k" @click="toggleFilter(k)"
          :class="activeFilter === k ? getKatActiveBtn(k) : 'bg-white text-gray-600 hover:bg-gray-50 border border-gray-200'"
          class="px-4 py-1.5 rounded-full text-sm font-semibold transition-all flex items-center gap-1">
          {{ getKatIcon(k) }} {{ k }}
        </button>
      </div>

      <!-- ─── Loading ─── -->
      <div v-if="loading" class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
        <div v-for="i in 8" :key="i" class="aspect-square bg-gray-200 animate-pulse rounded-2xl"></div>
      </div>

      <!-- ─── Empty State ─── -->
      <div v-else-if="photos.length === 0" class="flex flex-col items-center justify-center py-24 text-gray-400">
        <div class="w-24 h-24 bg-gray-100 rounded-3xl flex items-center justify-center text-5xl mb-4">📭</div>
        <p class="text-lg font-semibold text-gray-500">Belum ada foto</p>
        <p class="text-sm mt-1">Upload foto kegiatan kelas untuk memulai</p>
        <button @click="openUpload" class="btn-primary mt-6">+ Upload Foto Pertama</button>
      </div>

      <!-- ─── Masonry Grid ─── -->
      <div v-else class="columns-2 sm:columns-3 lg:columns-4 gap-4 space-y-4">
        <div v-for="photo in photos" :key="photo.id"
          class="break-inside-avoid relative group rounded-2xl overflow-hidden shadow-sm hover:shadow-xl transition-all duration-300 cursor-pointer bg-gray-100"
          @click="openLightbox(photo)">
          <!-- Gambar -->
          <img
            :src="`http://localhost:8000/uploads/${photo.image_path}`"
            :alt="photo.title"
            class="w-full object-cover transition-transform duration-500 group-hover:scale-105"
            loading="lazy"
            @error="onImgError"
          />
          <!-- Overlay -->
          <div class="absolute inset-0 bg-gradient-to-t from-black/70 via-black/10 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300 flex flex-col justify-end p-3">
            <span :class="getKatBadge(photo.kategori)" class="text-xs px-2 py-0.5 rounded-full font-bold w-fit mb-1">{{ photo.kategori }}</span>
            <p class="text-white font-bold text-sm leading-tight truncate">{{ photo.title }}</p>
            <p v-if="photo.description" class="text-white/70 text-xs mt-0.5 line-clamp-2">{{ photo.description }}</p>
            <p class="text-white/50 text-xs mt-1">{{ formatDate(photo.upload_date) }}</p>
          </div>
          <!-- Action buttons (always visible on mobile, hover on desktop) -->
          <div class="absolute top-2 right-2 flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity duration-200" @click.stop>
            <button @click.stop="openEdit(photo)" class="w-7 h-7 bg-white/90 rounded-full flex items-center justify-center text-xs hover:bg-white shadow transition-all" title="Edit">✏️</button>
            <button @click.stop="hapusFoto(photo)" class="w-7 h-7 bg-red-500/90 rounded-full flex items-center justify-center text-xs hover:bg-red-600 shadow transition-all" title="Hapus">🗑</button>
          </div>
        </div>
      </div>
    </div>

    <!-- ─── Lightbox Modal ─── -->
    <Teleport to="body">
      <div v-if="lightbox" class="fixed inset-0 z-50 flex items-center justify-center p-4" @click.self="lightbox = null">
        <div class="absolute inset-0 bg-black/85 backdrop-blur-sm" @click="lightbox = null"></div>
        <div class="relative z-10 max-w-4xl w-full bg-white rounded-3xl overflow-hidden shadow-2xl flex flex-col sm:flex-row max-h-[90vh]">
          <!-- Foto -->
          <div class="sm:flex-1 bg-gray-900 flex items-center justify-center min-h-[250px] sm:max-h-[90vh]">
            <img :src="`http://localhost:8000/uploads/${lightbox.image_path}`" :alt="lightbox.title" class="max-w-full max-h-full object-contain" />
          </div>
          <!-- Info panel -->
          <div class="sm:w-72 p-6 flex flex-col">
            <div class="flex items-start justify-between mb-4">
              <span :class="getKatBadge(lightbox.kategori)" class="text-xs px-3 py-1 rounded-full font-bold">{{ getKatIcon(lightbox.kategori) }} {{ lightbox.kategori }}</span>
              <button @click="lightbox = null" class="text-gray-400 hover:text-gray-600 text-xl leading-none ml-2">✕</button>
            </div>
            <h2 class="text-xl font-black text-gray-900 mb-2">{{ lightbox.title }}</h2>
            <p v-if="lightbox.description" class="text-gray-500 text-sm leading-relaxed mb-4">{{ lightbox.description }}</p>
            <p class="text-xs text-gray-400 mt-auto">📅 {{ formatDateFull(lightbox.upload_date) }}</p>
            <div class="flex gap-2 mt-4">
              <button @click="openEdit(lightbox); lightbox = null" class="flex-1 btn-outline text-sm py-2">✏️ Edit</button>
              <button @click="hapusFoto(lightbox); lightbox = null" class="flex-1 btn-danger text-sm py-2">🗑 Hapus</button>
            </div>
          </div>
        </div>
      </div>
    </Teleport>

    <!-- ─── Upload / Edit Modal ─── -->
    <Teleport to="body">
      <div v-if="showForm" class="fixed inset-0 z-50 flex items-center justify-center p-4" @click.self="closeForm">
        <div class="absolute inset-0 bg-black/60 backdrop-blur-sm" @click="closeForm"></div>
        <div class="relative z-10 bg-white rounded-3xl shadow-2xl w-full max-w-md p-6">
          <div class="flex items-center justify-between mb-5">
            <h2 class="text-xl font-black text-gray-900">{{ editingId ? '✏️ Edit Info Foto' : '📤 Upload Foto' }}</h2>
            <button @click="closeForm" class="text-gray-400 hover:text-gray-600 text-2xl leading-none">✕</button>
          </div>

          <form @submit.prevent="submitForm" class="space-y-4">
            <!-- Preview / Dropzone -->
            <div v-if="!editingId" class="relative">
              <div v-if="!previewUrl"
                class="border-2 border-dashed border-amber-300 rounded-2xl p-8 text-center cursor-pointer hover:bg-amber-50 transition-colors"
                @click="$refs.fileInput.click()"
                @dragover.prevent
                @drop.prevent="onDrop">
                <div class="text-5xl mb-3">🖼️</div>
                <p class="text-gray-600 font-semibold text-sm">Klik atau seret foto ke sini</p>
                <p class="text-xs text-gray-400 mt-1">JPG, PNG, GIF, WEBP</p>
              </div>
              <div v-else class="relative rounded-2xl overflow-hidden">
                <img :src="previewUrl" class="w-full max-h-52 object-cover rounded-2xl" />
                <button type="button" @click="clearFile" class="absolute top-2 right-2 w-7 h-7 bg-black/60 text-white rounded-full flex items-center justify-center text-sm hover:bg-black/80">✕</button>
              </div>
              <input ref="fileInput" type="file" accept="image/*" class="hidden" @change="onFileChange" />
            </div>

            <!-- Form Fields -->
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">Judul <span class="text-red-400">*</span></label>
              <input v-model="form.title" type="text" placeholder="Contoh: Hari Kartini 2026" class="input-field" required />
            </div>
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">Kategori</label>
              <div class="flex gap-2 flex-wrap">
                <button v-for="k in KATEGORI" :key="k" type="button"
                  @click="form.kategori = k"
                  :class="form.kategori === k ? getKatActiveBtn(k) : 'bg-gray-100 text-gray-600 hover:bg-gray-200'"
                  class="px-3 py-1.5 rounded-full text-xs font-bold transition-all">
                  {{ getKatIcon(k) }} {{ k }}
                </button>
              </div>
            </div>
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">Deskripsi <span class="text-gray-400 font-normal">(opsional)</span></label>
              <textarea v-model="form.description" rows="3" placeholder="Ceritakan kegiatan ini..." class="input-field resize-none text-sm"></textarea>
            </div>

            <div class="flex gap-3 pt-1">
              <button type="submit" :disabled="saving || (!editingId && !selectedFile)"
                class="flex-1 btn-primary disabled:opacity-50 disabled:cursor-not-allowed">
                {{ saving ? 'Menyimpan...' : (editingId ? 'Update' : '📤 Upload') }}
              </button>
              <button type="button" @click="closeForm" class="flex-1 btn-outline">Batal</button>
            </div>
          </form>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API = 'http://localhost:8000'
const KATEGORI = ['Kegiatan', 'Prestasi', 'Acara', 'Outing', 'Lainnya']

const photos = ref([])
const stats = ref(null)
const loading = ref(true)
const activeFilter = ref('')
const lightbox = ref(null)
const showForm = ref(false)
const editingId = ref(null)
const saving = ref(false)
const selectedFile = ref(null)
const previewUrl = ref(null)
const fileInput = ref(null)

const form = ref({ title: '', description: '', kategori: 'Kegiatan' })

// ─── Warna Kategori ───────────────────────────────────────────────────────────
const KAT_CONFIG = {
  'Kegiatan':        { badge: 'bg-blue-100 text-blue-700',   active: 'bg-blue-500 text-white shadow-sm shadow-blue-200',   color: 'text-blue-600',   icon: '🎨' },
  'Prestasi':        { badge: 'bg-yellow-100 text-yellow-700', active: 'bg-yellow-500 text-white shadow-sm shadow-yellow-200', color: 'text-yellow-600', icon: '🏆' },
  'Acara':           { badge: 'bg-purple-100 text-purple-700', active: 'bg-purple-500 text-white shadow-sm shadow-purple-200', color: 'text-purple-600', icon: '🎉' },
  'Outing':          { badge: 'bg-emerald-100 text-emerald-700', active: 'bg-emerald-500 text-white shadow-sm shadow-emerald-200', color: 'text-emerald-600', icon: '🌳' },
  'Lainnya':         { badge: 'bg-gray-100 text-gray-600',    active: 'bg-gray-600 text-white shadow-sm',                  color: 'text-gray-500',   icon: '📌' },
}
const getKatBadge     = (k) => KAT_CONFIG[k]?.badge   || 'bg-gray-100 text-gray-500'
const getKatActiveBtn = (k) => KAT_CONFIG[k]?.active  || 'bg-gray-500 text-white'
const getKatColor     = (k) => KAT_CONFIG[k]?.color   || 'text-gray-500'
const getKatIcon      = (k) => KAT_CONFIG[k]?.icon    || '📁'

// ─── Format tanggal ──────────────────────────────────────────────────────────
function formatDate(d) {
  try { return new Date(d).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' }) }
  catch { return d }
}
function formatDateFull(d) {
  try { return new Date(d).toLocaleDateString('id-ID', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }) }
  catch { return d }
}

// ─── Load data ────────────────────────────────────────────────────────────────
async function loadGallery() {
  loading.value = true
  try {
    const url = activeFilter.value
      ? `${API}/api/gallery/?kategori=${encodeURIComponent(activeFilter.value)}`
      : `${API}/api/gallery/`
    const [photosRes, statsRes] = await Promise.all([
      axios.get(url),
      axios.get(`${API}/api/gallery/stats`)
    ])
    photos.value = photosRes.data
    stats.value = statsRes.data
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

function toggleFilter(k) {
  activeFilter.value = activeFilter.value === k ? '' : k
  loadGallery()
}

// ─── Lightbox ────────────────────────────────────────────────────────────────
function openLightbox(photo) { lightbox.value = photo }

// ─── Upload form ─────────────────────────────────────────────────────────────
function openUpload() {
  editingId.value = null
  form.value = { title: '', description: '', kategori: 'Kegiatan' }
  selectedFile.value = null
  previewUrl.value = null
  showForm.value = true
}
function openEdit(photo) {
  editingId.value = photo.id
  form.value = { title: photo.title, description: photo.description || '', kategori: photo.kategori }
  showForm.value = true
}
function closeForm() { showForm.value = false; editingId.value = null; clearFile() }

function onFileChange(e) {
  const file = e.target.files[0]
  if (!file) return
  selectedFile.value = file
  previewUrl.value = URL.createObjectURL(file)
}
function onDrop(e) {
  const file = e.dataTransfer.files[0]
  if (!file || !file.type.startsWith('image/')) return
  selectedFile.value = file
  previewUrl.value = URL.createObjectURL(file)
}
function clearFile() {
  selectedFile.value = null
  if (previewUrl.value) URL.revokeObjectURL(previewUrl.value)
  previewUrl.value = null
  if (fileInput.value) fileInput.value.value = ''
}

async function submitForm() {
  saving.value = true
  try {
    if (editingId.value) {
      // Edit: kirim form-data
      const fd = new FormData()
      fd.append('title', form.value.title)
      fd.append('description', form.value.description || '')
      fd.append('kategori', form.value.kategori)
      await axios.put(`${API}/api/gallery/${editingId.value}`, fd)
    } else {
      // Upload baru
      const fd = new FormData()
      fd.append('title', form.value.title)
      fd.append('description', form.value.description || '')
      fd.append('kategori', form.value.kategori)
      fd.append('file', selectedFile.value)
      await axios.post(`${API}/api/gallery/`, fd)
    }
    closeForm()
    await loadGallery()
  } catch (e) {
    console.error(e)
    alert('Gagal menyimpan. Pastikan file gambar dipilih.')
  } finally {
    saving.value = false
  }
}

async function hapusFoto(photo) {
  if (!confirm(`Hapus foto "${photo.title}"?`)) return
  try {
    await axios.delete(`${API}/api/gallery/${photo.id}`)
    await loadGallery()
  } catch (e) { console.error(e) }
}

function onImgError(e) {
  e.target.src = 'data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="200" height="150"><rect fill="%23f3f4f6" width="200" height="150"/><text x="50%" y="50%" dominant-baseline="middle" text-anchor="middle" fill="%239ca3af" font-size="14">Foto tidak ditemukan</text></svg>'
}

onMounted(loadGallery)
</script>
