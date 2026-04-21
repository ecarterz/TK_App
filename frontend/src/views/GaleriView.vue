<template>
  <div class="max-w-6xl mx-auto px-4 py-8">
    <div class="flex items-center justify-between mb-6 flex-wrap gap-4">
      <div>
        <h1 class="text-2xl font-extrabold text-gray-800">📸 Galeri Kegiatan</h1>
        <p class="text-gray-500 text-sm mt-1">Dokumentasi kegiatan kelas</p>
      </div>
      <button @click="showForm = !showForm" class="btn-primary">
        {{ showForm ? '✕ Tutup' : '+ Upload Foto' }}
      </button>
    </div>

    <!-- Form Upload -->
    <div v-if="showForm" class="card mb-6 border-2 border-amber-200">
      <h2 class="font-bold text-gray-700 mb-4">Upload Foto Kegiatan</h2>
      <form @submit.prevent="uploadFoto" class="space-y-4">
        <div>
          <label class="block text-sm font-semibold text-gray-600 mb-1">Judul Kegiatan</label>
          <input v-model="form.title" type="text" placeholder="Contoh: Kegiatan Mewarnai" class="input-field" required />
        </div>
        <div>
          <label class="block text-sm font-semibold text-gray-600 mb-1">Pilih Foto</label>
          <input
            ref="fileInput"
            type="file"
            accept="image/*"
            @change="onFileChange"
            class="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-amber-100 file:text-amber-700 hover:file:bg-amber-200 cursor-pointer"
            required
          />
          <!-- Preview -->
          <img v-if="previewUrl" :src="previewUrl" class="mt-3 h-40 rounded-xl object-cover shadow-sm" />
        </div>
        <div class="flex gap-3">
          <button type="submit" :disabled="uploading" class="btn-secondary">
            {{ uploading ? 'Mengupload...' : '📤 Upload' }}
          </button>
          <button type="button" @click="resetForm" class="btn-outline">Batal</button>
        </div>
      </form>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="text-center py-12 text-gray-400">
      <div class="text-4xl mb-2">⏳</div>
      <p>Memuat galeri...</p>
    </div>

    <!-- Kosong -->
    <div v-else-if="gallery.length === 0" class="card text-center py-16 text-gray-400">
      <div class="text-5xl mb-3">📷</div>
      <p class="font-medium">Belum ada foto kegiatan</p>
      <p class="text-sm mt-1">Klik "Upload Foto" untuk menambahkan</p>
    </div>

    <!-- Grid Galeri -->
    <div v-else class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
      <div
        v-for="item in gallery"
        :key="item.id"
        class="bg-white rounded-2xl shadow-md overflow-hidden hover:shadow-xl transition-all hover:-translate-y-1 group"
      >
        <div class="relative overflow-hidden">
          <img
            :src="`http://localhost:8000${item.image_path}`"
            :alt="item.title"
            class="w-full h-52 object-cover group-hover:scale-105 transition-transform duration-300"
          />
          <button
            @click="hapusFoto(item.id)"
            class="absolute top-2 right-2 bg-red-500 hover:bg-red-600 text-white rounded-full w-8 h-8 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-all shadow-md"
          >
            ✕
          </button>
        </div>
        <div class="p-4">
          <h3 class="font-bold text-gray-800 truncate">{{ item.title }}</h3>
          <p class="text-xs text-gray-400 mt-1">{{ formatDate(item.upload_date) }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API = 'http://localhost:8000'
const gallery = ref([])
const loading = ref(true)
const showForm = ref(false)
const uploading = ref(false)
const form = ref({ title: '' })
const selectedFile = ref(null)
const previewUrl = ref(null)
const fileInput = ref(null)

function formatDate(dt) {
  return new Date(dt).toLocaleDateString('id-ID', { day: 'numeric', month: 'long', year: 'numeric' })
}

function onFileChange(e) {
  selectedFile.value = e.target.files[0]
  if (selectedFile.value) {
    previewUrl.value = URL.createObjectURL(selectedFile.value)
  }
}

function resetForm() {
  form.value.title = ''
  selectedFile.value = null
  previewUrl.value = null
  showForm.value = false
}

async function loadGallery() {
  loading.value = true
  try {
    const res = await axios.get(`${API}/api/gallery/`)
    gallery.value = res.data
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function uploadFoto() {
  if (!selectedFile.value) return
  uploading.value = true
  try {
    const fd = new FormData()
    fd.append('title', form.value.title)
    fd.append('file', selectedFile.value)
    await axios.post(`${API}/api/gallery/`, fd, { headers: { 'Content-Type': 'multipart/form-data' } })
    await loadGallery()
    resetForm()
  } catch (e) {
    console.error(e)
  } finally {
    uploading.value = false
  }
}

async function hapusFoto(id) {
  if (!confirm('Hapus foto ini?')) return
  try {
    await axios.delete(`${API}/api/gallery/${id}`)
    gallery.value = gallery.value.filter(g => g.id !== id)
  } catch (e) {
    console.error(e)
  }
}

onMounted(loadGallery)
</script>
