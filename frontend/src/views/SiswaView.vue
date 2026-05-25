<template>
  <div class="max-w-5xl mx-auto px-4 py-8">

    <!-- ─── Header ─── -->
    <div class="flex items-center justify-between mb-6 flex-wrap gap-4">
      <div>
        <h1 class="text-2xl font-extrabold text-gray-800">👥 Kelola Data Siswa</h1>
        <p class="text-gray-500 text-sm mt-1">Tambah, edit, dan hapus data siswa</p>
      </div>
      <button @click="openForm()" class="btn-primary">+ Tambah Siswa</button>
    </div>

    <!-- ─── Inklusi Stats Banner ─── -->
    <div v-if="inklusiStats" class="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-6">
      <div class="bg-white rounded-2xl border border-gray-100 shadow-sm p-4 flex flex-col items-center">
        <p class="text-3xl font-black text-gray-700">{{ inklusiStats.total_siswa }}</p>
        <p class="text-xs text-gray-400 mt-0.5 font-medium">Total Siswa</p>
      </div>
      <div class="bg-white rounded-2xl border border-gray-100 shadow-sm p-4 flex flex-col items-center">
        <p class="text-3xl font-black text-amber-600">{{ inklusiStats.total_reguler }}</p>
        <p class="text-xs text-gray-400 mt-0.5 font-medium">Reguler</p>
      </div>
      <div class="bg-purple-50 rounded-2xl border border-purple-200 shadow-sm p-4 flex flex-col items-center col-span-2 sm:col-span-1">
        <p class="text-3xl font-black text-purple-600">{{ inklusiStats.total_inklusi }}</p>
        <p class="text-xs text-purple-500 mt-0.5 font-medium">Inklusi / ABK</p>
      </div>
      <div v-if="inklusiStats.total_inklusi > 0" class="bg-white rounded-2xl border border-gray-100 shadow-sm p-4 col-span-2 sm:col-span-1">
        <p class="text-xs font-bold text-gray-600 mb-1">Jenis Kebutuhan</p>
        <div v-for="(jml, jenis) in inklusiStats.by_jenis_kebutuhan" :key="jenis" class="flex justify-between items-center mt-1">
          <span class="text-xs text-gray-500 truncate mr-1">{{ jenis }}</span>
          <span class="text-xs font-bold text-purple-600">{{ jml }}</span>
        </div>
      </div>
    </div>

    <!-- ─── Filter Tabs ─── -->
    <div class="flex gap-2 mb-4 flex-wrap">
      <button @click="activeTab = 'semua'" :class="activeTab === 'semua' ? 'bg-amber-500 text-white' : 'bg-white text-gray-600 border border-gray-200'" class="px-4 py-1.5 rounded-full text-sm font-semibold transition-all">
        Semua
      </button>
      <button @click="activeTab = 'reguler'" :class="activeTab === 'reguler' ? 'bg-amber-500 text-white' : 'bg-white text-gray-600 border border-gray-200'" class="px-4 py-1.5 rounded-full text-sm font-semibold transition-all">
        Reguler
      </button>
      <button @click="activeTab = 'inklusi'" :class="activeTab === 'inklusi' ? 'bg-purple-600 text-white' : 'bg-white text-purple-600 border border-purple-200'" class="px-4 py-1.5 rounded-full text-sm font-semibold transition-all flex items-center gap-1">
        🧩 Inklusi / ABK
      </button>
    </div>

    <!-- ─── Modal Form Tambah/Edit ─── -->
    <div v-if="showModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4 overflow-y-auto">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-lg p-6 my-4">
        <h2 class="font-bold text-lg text-gray-800 mb-4">{{ editingId ? '✏️ Edit Siswa' : '➕ Tambah Siswa Baru' }}</h2>
        <form @submit.prevent="submitForm" class="space-y-4">
          <!-- Data Dasar -->
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Nama Lengkap</label>
            <input v-model="form.name" type="text" placeholder="Nama siswa" class="input-field" required />
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">Jenis Kelamin</label>
              <select v-model="form.jenis_kelamin" class="input-field">
                <option value="">-- Pilih --</option>
                <option value="Laki-laki">Laki-laki</option>
                <option value="Perempuan">Perempuan</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">Tanggal Lahir</label>
              <input v-model="form.birth_date" type="date" class="input-field" required />
            </div>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">Kelas</label>
              <select v-model="form.kelas" class="input-field" required>
                <option value="">-- Pilih kelas --</option>
                <option v-for="k in kelasList" :key="k.id" :value="k.nama_kelas">{{ k.nama_kelas }}</option>
                <option value="TK A">TK A (Umum)</option>
                <option value="TK B">TK B (Umum)</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">Nama Orang Tua / Wali</label>
              <input v-model="form.nama_orang_tua" type="text" placeholder="Nama wali siswa" class="input-field" />
            </div>
          </div>

          <!-- Inklusi Toggle -->
          <div class="rounded-2xl border-2 p-4 transition-colors" :class="form.is_inklusi ? 'border-purple-300 bg-purple-50' : 'border-gray-100 bg-gray-50'">
            <label class="flex items-center gap-3 cursor-pointer select-none">
              <div class="relative">
                <input type="checkbox" v-model="form.is_inklusi" class="sr-only" />
                <div class="w-12 h-6 rounded-full transition-colors" :class="form.is_inklusi ? 'bg-purple-500' : 'bg-gray-300'"></div>
                <div class="absolute top-0.5 left-0.5 w-5 h-5 bg-white rounded-full shadow transition-transform" :class="form.is_inklusi ? 'translate-x-6' : 'translate-x-0'"></div>
              </div>
              <div>
                <p class="font-bold text-sm" :class="form.is_inklusi ? 'text-purple-700' : 'text-gray-600'">🧩 Siswa Berkebutuhan Khusus (Inklusi)</p>
                <p class="text-xs text-gray-400 mt-0.5">Centang jika siswa ini termasuk ABK</p>
              </div>
            </label>

            <!-- Inklusi Fields (muncul jika toggle aktif) -->
            <transition name="slide">
              <div v-if="form.is_inklusi" class="mt-4 space-y-3">
                <div>
                  <label class="block text-sm font-semibold text-purple-700 mb-1">Jenis Kebutuhan</label>
                  <select v-model="form.jenis_kebutuhan" class="input-field border-purple-200 focus:ring-purple-400">
                    <option value="">-- Pilih jenis kebutuhan --</option>
                    <optgroup label="Dapat Terlayani di Kelas Reguler">
                      <option value="Kesulitan belajar ringan">Kesulitan belajar ringan (lambat membaca/menulis)</option>
                      <option value="ADHD ringan-sedang">ADHD ringan – sedang</option>
                      <option value="ASD (dapat mengikuti arahan dasar)">ASD – masih bisa mengikuti arahan dasar</option>
                      <option value="Hambatan bicara ringan">Hambatan bicara ringan</option>
                      <option value="Tunarungu/tunanetra ringan">Tunarungu / tunanetra ringan (dibantu alat)</option>
                      <option value="Butuh adaptasi cara belajar">Butuh adaptasi cara belajar</option>
                    </optgroup>
                    <optgroup label="Perlu Pertimbangan Lebih">
                      <option value="ASD (butuh pendamping penuh)">ASD – butuh pendamping penuh</option>
                      <option value="Hambatan intelektual berat">Hambatan intelektual berat</option>
                      <option value="Kesulitan perilaku intens">Kesulitan perilaku sangat intens</option>
                      <option value="Butuh terapi khusus terus-menerus">Butuh terapi / penanganan khusus terus-menerus</option>
                      <option value="Lainnya">Lainnya</option>
                    </optgroup>
                  </select>
                </div>
                <div>
                  <label class="block text-sm font-semibold text-purple-700 mb-1">Catatan Penanganan Khusus</label>
                  <textarea v-model="form.catatan_inklusi" rows="3" placeholder="Contoh: Guru perlu memberikan instruksi lebih pelan, duduk di barisan depan, dll." class="input-field border-purple-200 focus:ring-purple-400 resize-none text-sm"></textarea>
                </div>
              </div>
            </transition>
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

    <!-- ─── Loading ─── -->
    <div v-if="loading" class="text-center py-12 text-gray-400">
      <div class="text-4xl mb-2">⏳</div>
      <p>Memuat data...</p>
    </div>

    <!-- ─── Kosong ─── -->
    <div v-else-if="filteredSiswa.length === 0" class="card text-center py-16 text-gray-400">
      <div class="text-5xl mb-3">{{ activeTab === 'inklusi' ? '🧩' : '👶' }}</div>
      <p class="font-medium">{{ activeTab === 'inklusi' ? 'Belum ada siswa inklusi' : 'Belum ada data siswa' }}</p>
      <p class="text-sm mt-1">Klik "Tambah Siswa" untuk memulai</p>
    </div>

    <!-- ─── Tabel Siswa ─── -->
    <div v-else class="card">
      <div class="flex items-center justify-between mb-4 flex-wrap gap-2">
        <p class="text-sm text-gray-500">Menampilkan <span class="font-bold text-gray-700">{{ filteredSiswa.length }}</span> siswa</p>
        <input v-model="search" type="text" placeholder="Cari nama..." class="input-field max-w-xs text-sm" />
      </div>
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead>
            <tr class="border-b border-gray-100">
              <th class="text-left py-3 px-3 text-sm font-semibold text-gray-600">No</th>
              <th class="text-left py-3 px-3 text-sm font-semibold text-gray-600">Nama</th>
              <th class="text-left py-3 px-3 text-sm font-semibold text-gray-600 hidden md:table-cell">JK</th>
              <th class="text-left py-3 px-3 text-sm font-semibold text-gray-600 hidden sm:table-cell">Tanggal Lahir</th>
              <th class="text-left py-3 px-3 text-sm font-semibold text-gray-600">Kelas</th>
              <th class="text-left py-3 px-3 text-sm font-semibold text-gray-600 hidden lg:table-cell">Orang Tua</th>
              <th class="text-left py-3 px-3 text-sm font-semibold text-gray-600">Status</th>
              <th class="text-left py-3 px-3 text-sm font-semibold text-gray-600">Aksi</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(s, idx) in filteredSiswa" :key="s.id"
              class="border-b border-gray-50 hover:bg-amber-50 transition-colors"
              :class="s.is_inklusi ? 'bg-purple-50/40' : ''">
              <td class="py-3 px-3 text-sm text-gray-400">{{ idx + 1 }}</td>
              <td class="py-3 px-3">
                <div class="flex items-center gap-2">
                  <span class="font-semibold text-gray-800">{{ s.name }}</span>
                  <span v-if="s.is_inklusi" class="text-xs bg-purple-100 text-purple-700 px-2 py-0.5 rounded-full font-bold shrink-0">🧩 ABK</span>
                </div>
                <p v-if="s.is_inklusi && s.jenis_kebutuhan" class="text-xs text-purple-500 mt-0.5">{{ s.jenis_kebutuhan }}</p>
              </td>
              <td class="py-3 px-3 text-sm text-gray-500 hidden md:table-cell">
                <span :class="s.jenis_kelamin === 'Laki-laki' ? 'text-blue-600' : s.jenis_kelamin === 'Perempuan' ? 'text-pink-600' : 'text-gray-300'">
                  {{ s.jenis_kelamin === 'Laki-laki' ? '♂' : s.jenis_kelamin === 'Perempuan' ? '♀' : '-' }}
                </span>
              </td>
              <td class="py-3 px-3 text-sm text-gray-500 hidden sm:table-cell">{{ formatDate(s.birth_date) }}</td>
              <td class="py-3 px-3">
                <span class="bg-amber-100 text-amber-700 text-xs font-semibold px-2 py-1 rounded-full">{{ s.kelas }}</span>
              </td>
              <td class="py-3 px-3 text-sm text-gray-500 hidden lg:table-cell">{{ s.nama_orang_tua || '-' }}</td>
              <td class="py-3 px-3">
                <span v-if="s.is_inklusi" class="text-xs bg-purple-100 text-purple-700 px-2 py-1 rounded-full font-semibold">Inklusi</span>
                <span v-else class="text-xs bg-gray-100 text-gray-500 px-2 py-1 rounded-full font-semibold">Reguler</span>
              </td>
              <td class="py-3 px-3">
                <div class="flex gap-2 flex-wrap">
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
const kelasList = ref([])
const loading = ref(true)
const saving = ref(false)
const showModal = ref(false)
const editingId = ref(null)
const search = ref('')
const activeTab = ref('semua')
const inklusiStats = ref(null)

const EMPTY_FORM = () => ({
  name: '', birth_date: '', jenis_kelamin: '', kelas: '', nama_orang_tua: '',
  is_inklusi: false, jenis_kebutuhan: '', catatan_inklusi: ''
})
const form = ref(EMPTY_FORM())

// ─── Filter berdasarkan tab aktif ────────────────────────────────────────────
const filteredSiswa = computed(() => {
  let list = siswaList.value
  if (activeTab.value === 'inklusi') list = list.filter(s => s.is_inklusi)
  if (activeTab.value === 'reguler') list = list.filter(s => !s.is_inklusi)
  if (search.value) list = list.filter(s => s.name.toLowerCase().includes(search.value.toLowerCase()))
  return list
})

function formatDate(d) {
  if (!d) return '-'
  return new Date(d + 'T00:00:00').toLocaleDateString('id-ID', { day: 'numeric', month: 'long', year: 'numeric' })
}

function openForm(siswa = null) {
  if (siswa) {
    editingId.value = siswa.id
    form.value = {
      name: siswa.name,
      birth_date: siswa.birth_date,
      jenis_kelamin: siswa.jenis_kelamin || '',
      kelas: siswa.kelas,
      nama_orang_tua: siswa.nama_orang_tua || '',
      is_inklusi: siswa.is_inklusi || false,
      jenis_kebutuhan: siswa.jenis_kebutuhan || '',
      catatan_inklusi: siswa.catatan_inklusi || ''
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
}

async function loadSiswa() {
  loading.value = true
  try {
    const [siswaRes, statsRes, kelasRes] = await Promise.all([
      axios.get(`${API}/api/students/`),
      axios.get(`${API}/api/students/inklusi/stats`),
      axios.get(`${API}/api/kelas/`),
    ])
    siswaList.value = siswaRes.data
    inklusiStats.value = statsRes.data
    kelasList.value = kelasRes.data
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function submitForm() {
  saving.value = true
  try {
    const payload = {
      name: form.value.name,
      birth_date: form.value.birth_date,
      jenis_kelamin: form.value.jenis_kelamin || null,
      kelas: form.value.kelas,
      nama_orang_tua: form.value.nama_orang_tua || null,
      is_inklusi: form.value.is_inklusi,
      jenis_kebutuhan: form.value.is_inklusi ? (form.value.jenis_kebutuhan || null) : null,
      catatan_inklusi: form.value.is_inklusi ? (form.value.catatan_inklusi || null) : null,
    }
    if (editingId.value) {
      await axios.put(`${API}/api/students/${editingId.value}`, payload)
    } else {
      await axios.post(`${API}/api/students/`, payload)
    }
    await loadSiswa()
    closeModal()
  } catch (e) {
    console.error(e)
    alert('Gagal menyimpan data siswa.')
  } finally {
    saving.value = false
  }
}

async function hapusSiswa(id) {
  if (!confirm('Hapus siswa ini? Data absensi terkait juga akan terhapus.')) return
  try {
    await axios.delete(`${API}/api/students/${id}`)
    await loadSiswa()
  } catch (e) {
    console.error(e)
  }
}

onMounted(loadSiswa)
</script>

<style scoped>
.slide-enter-active, .slide-leave-active {
  transition: all 0.25s ease;
  overflow: hidden;
}
.slide-enter-from, .slide-leave-to {
  max-height: 0;
  opacity: 0;
  transform: translateY(-4px);
}
.slide-enter-to, .slide-leave-from {
  max-height: 500px;
  opacity: 1;
  transform: translateY(0);
}
</style>
