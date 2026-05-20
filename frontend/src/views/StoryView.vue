<template>
  <div class="max-w-5xl mx-auto px-4 py-8">

    <!-- Header -->
    <div class="flex items-center justify-between mb-6 flex-wrap gap-4">
      <div>
        <h1 class="text-2xl font-extrabold text-gray-800">📖 Story Learning</h1>
        <p class="text-gray-500 text-sm mt-1">Catatan perkembangan anak per aspek</p>
      </div>
      <button @click="openForm()" class="btn-primary">+ Tambah Catatan</button>
    </div>

    <!-- Filter Nama -->
    <div class="flex gap-3 items-center mb-5 flex-wrap">
      <input
        v-model="searchNama"
        @input="loadStories"
        type="text"
        placeholder="🔍 Cari nama anak..."
        class="input-field max-w-xs text-sm"
      />
      <span v-if="stories.length" class="text-sm text-gray-400">
        {{ stories.length }} catatan ditemukan
      </span>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="text-center py-12 text-gray-400">
      <div class="text-4xl mb-2">⏳</div><p>Memuat catatan...</p>
    </div>

    <!-- Kosong -->
    <div v-else-if="stories.length === 0" class="card text-center py-16 text-gray-400">
      <div class="text-5xl mb-3">📖</div>
      <p class="font-medium">Belum ada catatan perkembangan</p>
      <p class="text-sm mt-1">Klik "+ Tambah Catatan" untuk memulai</p>
    </div>

    <!-- Daftar Story -->
    <div v-else class="space-y-4">
      <div
        v-for="s in stories" :key="s.id"
        class="card hover:shadow-lg transition-all hover:-translate-y-0.5 border border-gray-100"
      >
        <!-- Card Header -->
        <div class="flex items-start justify-between gap-3 mb-4">
          <div>
            <div class="flex items-center gap-2 flex-wrap">
              <span class="text-lg font-extrabold text-gray-800">👶 {{ s.nama_anak }}</span>
              <span class="text-sm text-gray-400 bg-amber-50 px-2 py-0.5 rounded-full">{{ formatDate(s.date) }}</span>
            </div>
          </div>
          <div class="flex gap-2 shrink-0">
            <button @click="openForm(s)" class="text-xs btn-outline py-1 px-3">Edit</button>
            <button @click="hapusStory(s.id)" class="text-xs btn-danger py-1 px-3">Hapus</button>
          </div>
        </div>

        <!-- Aspek Grid -->
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 mb-3">
          <div class="aspek-card bg-blue-50 border-blue-200">
            <span class="aspek-label text-blue-700">🧠 Kognitif</span>
            <p class="aspek-text">{{ s.catatan_kognitif }}</p>
          </div>
          <div class="aspek-card bg-purple-50 border-purple-200">
            <span class="aspek-label text-purple-700">💬 Bahasa</span>
            <p class="aspek-text">{{ s.catatan_bahasa }}</p>
          </div>
          <div class="aspek-card bg-emerald-50 border-emerald-200">
            <span class="aspek-label text-emerald-700">🏃 Motorik Kasar</span>
            <p class="aspek-text">{{ s.catatan_motorik_kasar }}</p>
          </div>
          <div class="aspek-card bg-teal-50 border-teal-200">
            <span class="aspek-label text-teal-700">✏️ Motorik Halus</span>
            <p class="aspek-text">{{ s.catatan_motorik_halus }}</p>
          </div>
          <div class="aspek-card bg-pink-50 border-pink-200">
            <span class="aspek-label text-pink-700">❤️ Sosial Emosional</span>
            <p class="aspek-text">{{ s.catatan_sosial_emosional }}</p>
          </div>
          <div class="aspek-card bg-amber-50 border-amber-200">
            <span class="aspek-label text-amber-700">🎨 Seni</span>
            <p class="aspek-text">{{ s.catatan_seni }}</p>
          </div>
        </div>

        <!-- Foto (jika ada) -->
        <div v-if="s.foto_path" class="mt-2">
          <img
            :src="`http://localhost:8000${s.foto_path}`"
            alt="Foto kegiatan"
            class="rounded-xl max-h-48 object-cover border border-gray-200"
          />
        </div>
      </div>
    </div>

    <!-- ─── Modal Form ─── -->
    <div v-if="showModal" class="fixed inset-0 bg-black/50 flex items-start justify-center z-50 p-4 overflow-y-auto">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-2xl p-6 my-6">
        <h2 class="font-bold text-lg text-gray-800 mb-5">
          {{ editingId ? '✏️ Edit Catatan Perkembangan' : '➕ Catatan Perkembangan Baru' }}
        </h2>
        <form @submit.prevent="submitStory" class="space-y-4">

          <!-- Nama Anak & Tanggal -->
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">
                Nama Anak <span class="text-red-400">*</span>
              </label>
              <input
                v-model="form.nama_anak"
                type="text"
                placeholder="Contoh: Anami"
                class="input-field"
                required
              />
            </div>
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">
                Tanggal <span class="text-red-400">*</span>
              </label>
              <input v-model="form.date" type="date" class="input-field" required />
            </div>
          </div>

          <!-- Divider -->
          <div class="border-t border-gray-100 pt-2">
            <p class="text-xs font-bold text-gray-400 uppercase tracking-wide mb-3">
              Catatan Per Aspek Perkembangan (semua wajib diisi)
            </p>
          </div>

          <!-- 6 Aspek -->
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-semibold text-blue-700 mb-1">🧠 Kognitif *</label>
              <textarea
                v-model="form.catatan_kognitif"
                rows="3"
                placeholder="Contoh: Mampu mengenal angka 1-15, mengelompokkan benda berdasarkan warna..."
                class="input-field resize-none text-sm"
                required
              ></textarea>
            </div>
            <div>
              <label class="block text-sm font-semibold text-purple-700 mb-1">💬 Bahasa *</label>
              <textarea
                v-model="form.catatan_bahasa"
                rows="3"
                placeholder="Contoh: Lancar bicara, kosakata kaya, mulai membaca suku kata..."
                class="input-field resize-none text-sm"
                required
              ></textarea>
            </div>
            <div>
              <label class="block text-sm font-semibold text-emerald-700 mb-1">🏃 Motorik Kasar *</label>
              <textarea
                v-model="form.catatan_motorik_kasar"
                rows="3"
                placeholder="Contoh: Berlari, melompat, keseimbangan tubuh, koordinasi gerak..."
                class="input-field resize-none text-sm"
                required
              ></textarea>
            </div>
            <div>
              <label class="block text-sm font-semibold text-teal-700 mb-1">✏️ Motorik Halus *</label>
              <textarea
                v-model="form.catatan_motorik_halus"
                rows="3"
                placeholder="Contoh: Menggunting, mewarnai, memegang pensil, meronce..."
                class="input-field resize-none text-sm"
                required
              ></textarea>
            </div>
            <div>
              <label class="block text-sm font-semibold text-pink-700 mb-1">❤️ Sosial Emosional *</label>
              <textarea
                v-model="form.catatan_sosial_emosional"
                rows="3"
                placeholder="Contoh: Berbagi dengan teman, antri, mengelola emosi..."
                class="input-field resize-none text-sm"
                required
              ></textarea>
            </div>
            <div>
              <label class="block text-sm font-semibold text-amber-700 mb-1">🎨 Seni *</label>
              <textarea
                v-model="form.catatan_seni"
                rows="3"
                placeholder="Contoh: Menggambar, bernyanyi, berkreasi dengan berbagai media..."
                class="input-field resize-none text-sm"
                required
              ></textarea>
            </div>
          </div>

          <!-- Upload Foto -->
          <div class="border-t border-gray-100 pt-3">
            <label class="block text-sm font-semibold text-gray-600 mb-2">📷 Upload Foto (opsional)</label>
            <div
              class="border-2 border-dashed border-gray-200 rounded-xl p-4 text-center cursor-pointer hover:border-amber-300 transition-colors"
              @click="$refs.fotoInput.click()"
              @dragover.prevent
              @drop.prevent="handleDrop"
            >
              <div v-if="fotoPreview">
                <img :src="fotoPreview" class="max-h-36 mx-auto rounded-lg object-cover mb-2" />
                <p class="text-xs text-gray-400">Klik untuk ganti foto</p>
              </div>
              <div v-else>
                <div class="text-3xl mb-1">📷</div>
                <p class="text-sm text-gray-400">Klik atau drag foto ke sini</p>
                <p class="text-xs text-gray-300 mt-0.5">JPG, PNG, WEBP (maks 5MB)</p>
              </div>
              <input
                ref="fotoInput"
                type="file"
                accept="image/*"
                class="hidden"
                @change="handleFotoChange"
              />
            </div>
          </div>

          <!-- Tombol Aksi -->
          <div class="flex gap-3 pt-1">
            <button type="submit" :disabled="saving" class="btn-primary flex-1">
              {{ saving ? 'Menyimpan...' : (editingId ? 'Update Catatan' : 'Simpan Catatan') }}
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

const stories = ref([])
const loading = ref(true)
const showModal = ref(false)
const editingId = ref(null)
const saving = ref(false)
const searchNama = ref('')
const fotoFile = ref(null)
const fotoPreview = ref(null)
const fotoInput = ref(null)

const EMPTY_FORM = () => ({
  nama_anak: '',
  date: new Date().toISOString().split('T')[0],
  catatan_kognitif: '',
  catatan_bahasa: '',
  catatan_motorik_kasar: '',
  catatan_motorik_halus: '',
  catatan_sosial_emosional: '',
  catatan_seni: '',
  foto_path: null,
})

const form = ref(EMPTY_FORM())

function formatDate(d) {
  return new Date(d + 'T00:00:00').toLocaleDateString('id-ID', {
    weekday: 'short', day: 'numeric', month: 'long', year: 'numeric'
  })
}

function openForm(s = null) {
  fotoFile.value = null
  fotoPreview.value = null
  if (s) {
    editingId.value = s.id
    form.value = {
      nama_anak: s.nama_anak,
      date: s.date,
      catatan_kognitif: s.catatan_kognitif,
      catatan_bahasa: s.catatan_bahasa,
      catatan_motorik_kasar: s.catatan_motorik_kasar,
      catatan_motorik_halus: s.catatan_motorik_halus,
      catatan_sosial_emosional: s.catatan_sosial_emosional,
      catatan_seni: s.catatan_seni,
      foto_path: s.foto_path,
    }
    if (s.foto_path) {
      fotoPreview.value = `${API}${s.foto_path}`
    }
  } else {
    editingId.value = null
    form.value = EMPTY_FORM()
  }
  showModal.value = true
}

function closeModal() {
  showModal.value = false
  editingId.value = null
  fotoFile.value = null
  fotoPreview.value = null
}

function handleFotoChange(e) {
  const file = e.target.files[0]
  if (!file) return
  fotoFile.value = file
  fotoPreview.value = URL.createObjectURL(file)
}

function handleDrop(e) {
  const file = e.dataTransfer.files[0]
  if (!file) return
  fotoFile.value = file
  fotoPreview.value = URL.createObjectURL(file)
}

async function loadStories() {
  loading.value = true
  try {
    const params = searchNama.value ? { nama_anak: searchNama.value } : {}
    const res = await axios.get(`${API}/api/story/`, { params })
    stories.value = res.data
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function submitStory() {
  saving.value = true
  try {
    let savedId = editingId.value
    if (editingId.value) {
      await axios.put(`${API}/api/story/${editingId.value}`, form.value)
    } else {
      const res = await axios.post(`${API}/api/story/`, form.value)
      savedId = res.data.id
    }
    // Upload foto jika ada file baru
    if (fotoFile.value && savedId) {
      const fd = new FormData()
      fd.append('file', fotoFile.value)
      await axios.post(`${API}/api/story/${savedId}/upload-foto`, fd, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
    }
    await loadStories()
    closeModal()
  } catch (e) {
    console.error(e)
    alert('Gagal menyimpan catatan.')
  } finally {
    saving.value = false
  }
}

async function hapusStory(id) {
  if (!confirm('Hapus catatan perkembangan ini?')) return
  try {
    await axios.delete(`${API}/api/story/${id}`)
    await loadStories()
  } catch (e) {
    console.error(e)
  }
}

onMounted(loadStories)
</script>

<style scoped>
.aspek-card {
  @apply rounded-xl border p-3;
}
.aspek-label {
  @apply text-xs font-bold block mb-1;
}
.aspek-text {
  @apply text-xs text-gray-600 leading-relaxed line-clamp-3;
}
</style>
