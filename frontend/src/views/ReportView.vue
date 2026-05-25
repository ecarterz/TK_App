<template>
  <div class="max-w-5xl mx-auto px-4 py-8">

    <!-- Header -->
    <div class="flex items-center justify-between mb-6 flex-wrap gap-4">
      <div>
        <h1 class="text-2xl font-extrabold text-gray-800">📊 Report Perkembangan Anak</h1>
        <p class="text-gray-500 text-sm mt-1">Penilaian capaian per aspek dengan metode Weighted Score</p>
      </div>
      <button @click="openForm()" class="btn-primary">+ Buat Report</button>
    </div>

    <!-- Tab Navigasi -->
    <div class="flex gap-2 mb-6 border-b border-gray-100">
      <button
        @click="activeTab = 'list'"
        :class="activeTab === 'list' ? 'border-b-2 border-amber-500 text-amber-700 font-bold' : 'text-gray-500'"
        class="pb-2 px-3 text-sm transition-all"
      >📋 Riwayat Report</button>
      <button
        v-if="selectedReport"
        @click="activeTab = 'detail'"
        :class="activeTab === 'detail' ? 'border-b-2 border-amber-500 text-amber-700 font-bold' : 'text-gray-500'"
        class="pb-2 px-3 text-sm transition-all"
      >📄 Detail Report</button>
    </div>

    <!-- ═══ TAB: LIST REPORT ═══ -->
    <div v-if="activeTab === 'list'">
      <div v-if="loadingList" class="text-center py-12 text-gray-400">
        <div class="text-4xl mb-2">⏳</div><p>Memuat data...</p>
      </div>
      <div v-else-if="reports.length === 0" class="card text-center py-16 text-gray-400">
        <div class="text-5xl mb-3">📊</div>
        <p class="font-medium">Belum ada report</p>
        <p class="text-sm mt-1">Klik "+ Buat Report" untuk memulai</p>
      </div>
      <div v-else class="space-y-3">
        <div
          v-for="r in reports" :key="r.id"
          @click="viewReport(r)"
          class="card border border-gray-100 hover:shadow-md cursor-pointer transition-all hover:-translate-y-0.5"
        >
          <div class="flex items-center justify-between flex-wrap gap-2">
            <div class="flex items-center gap-3">
              <div
                class="w-12 h-12 rounded-xl flex items-center justify-center text-xl font-black shrink-0"
                :class="getStatusBg(r.status_akhir)"
              >{{ getStatusIcon(r.status_akhir) }}</div>
              <div>
                <p class="font-bold text-gray-800">{{ r.murid_name || 'Siswa #' + r.student_id }}</p>
                <p class="text-xs text-gray-400 mt-0.5">{{ r.murid_kelas }} · Periode: {{ r.periode }}</p>
              </div>
            </div>
            <div class="flex items-center gap-3">
              <div class="text-right">
                <p class="text-lg font-black" :class="getStatusColor(r.status_akhir)">
                  {{ r.status_akhir }}
                </p>
                <p class="text-xs text-gray-400">{{ r.persentase }}%</p>
              </div>
              <div class="flex gap-2">
                <button @click.stop="openForm(r)" class="text-xs btn-outline py-1 px-2">Edit</button>
                <button @click.stop="hapusReport(r.id)" class="text-xs btn-danger py-1 px-2">Hapus</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- ═══ TAB: DETAIL REPORT ═══ -->
    <div v-if="activeTab === 'detail' && selectedReport" class="space-y-5">

      <!-- Print Button -->
      <div class="flex justify-end gap-2">
        <button @click="printReport" class="btn-outline text-sm">🖨️ Cetak</button>
        <button @click="activeTab = 'list'" class="btn-outline text-sm">← Kembali</button>
      </div>

      <!-- Kartu Identitas -->
      <div class="card border-2 border-amber-100" id="report-content">
        <div class="flex items-start justify-between flex-wrap gap-3 mb-6">
          <div>
            <h2 class="text-xl font-extrabold text-gray-800">{{ selectedReport.murid_name }}</h2>
            <div class="mt-1 space-y-0.5">
              <p class="text-sm text-gray-500">
                <span class="font-semibold text-gray-600">Usia</span>: {{ hitungUsia(selectedReport.murid_birth_date) }}
              </p>
              <p class="text-sm text-gray-500">
                <span class="font-semibold text-gray-600">Kelas</span>: {{ selectedReport.murid_kelas }}
              </p>
              <p class="text-sm text-gray-500">
                <span class="font-semibold text-gray-600">Periode</span>: {{ selectedReport.periode }}
              </p>
            </div>
          </div>
          <div class="text-center">
            <div
              class="w-20 h-20 rounded-2xl flex flex-col items-center justify-center shadow-md"
              :class="getStatusBg(selectedReport.status_akhir)"
            >
              <span class="text-2xl">{{ getStatusIcon(selectedReport.status_akhir) }}</span>
              <span class="text-xs font-black mt-1" :class="getStatusColor(selectedReport.status_akhir)">
                {{ selectedReport.status_akhir }}
              </span>
            </div>
            <p class="text-xs text-gray-400 mt-1">{{ selectedReport.persentase }}%</p>
          </div>
        </div>

        <!-- Tabel Capaian Per Aspek -->
        <div class="mb-5">
          <h3 class="font-bold text-gray-700 mb-3">📋 CAPAIAN PER ASPEK</h3>
          <div class="overflow-x-auto rounded-xl border border-gray-100">
            <table class="w-full text-sm">
              <thead>
                <tr class="bg-blue-900 text-white">
                  <th class="text-left py-2.5 px-4 font-semibold">Aspek</th>
                  <th class="text-center py-2.5 px-4 font-semibold">Level</th>
                  <th class="text-center py-2.5 px-4 font-semibold">Bobot</th>
                  <th class="text-center py-2.5 px-4 font-semibold">Skor × Bobot</th>
                  <th class="text-center py-2.5 px-4 font-semibold">Status</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="aspek in getAspekRows(selectedReport)" :key="aspek.kode"
                  class="border-b border-gray-50 hover:bg-gray-50"
                >
                  <td class="py-2.5 px-4 font-medium text-gray-700">{{ aspek.nama }}</td>
                  <td class="py-2.5 px-4 text-center">
                    <span
                      class="font-bold px-2 py-0.5 rounded text-xs"
                      :class="getLevelBadge(aspek.level)"
                    >{{ aspek.level }}</span>
                  </td>
                  <td class="py-2.5 px-4 text-center text-gray-500">{{ aspek.bobot }}</td>
                  <td class="py-2.5 px-4 text-center font-bold" :class="getContribColor(aspek.sxw)">
                    {{ aspek.sxw.toFixed(2) }}
                  </td>
                  <td class="py-2.5 px-4 text-center">
                    <span class="text-base">{{ getLevelIcon(aspek.level) }}</span>
                  </td>
                </tr>
              </tbody>
              <tfoot>
                <tr class="bg-gray-50 font-bold">
                  <td class="py-2.5 px-4 text-gray-700">TOTAL</td>
                  <td></td>
                  <td class="py-2.5 px-4 text-center text-gray-600">1.00</td>
                  <td class="py-2.5 px-4 text-center text-lg font-black" :class="getStatusColor(selectedReport.status_akhir)">
                    {{ selectedReport.skor_total.toFixed(2) }}
                  </td>
                  <td></td>
                </tr>
              </tfoot>
            </table>
          </div>
        </div>

        <!-- Status Keseluruhan -->
        <div
          class="rounded-xl p-4 mb-4 border-2"
          :class="getStatusBorderBg(selectedReport.status_akhir)"
        >
          <p class="font-bold text-sm mb-1 text-gray-600">STATUS KESELURUHAN</p>
          <p class="text-xl font-extrabold" :class="getStatusColor(selectedReport.status_akhir)">
            {{ getStatusLabel(selectedReport.status_akhir) }}
          </p>
          <p class="text-sm text-gray-500 mt-0.5">
            Skor: {{ selectedReport.skor_total.toFixed(4) }} / 4.00 · {{ selectedReport.persentase }}%
          </p>
        </div>

        <!-- Aspek Perlu Perhatian -->
        <div v-if="getAspekPerhatian(selectedReport).length > 0" class="rounded-xl bg-red-50 border border-red-200 p-4 mb-4">
          <p class="font-bold text-red-700 text-sm mb-2">⚠️ Perlu Perhatian Khusus</p>
          <div class="flex flex-wrap gap-2">
            <span
              v-for="a in getAspekPerhatian(selectedReport)" :key="a.kode"
              class="bg-red-100 text-red-700 text-xs font-semibold px-3 py-1 rounded-full"
            >→ {{ a.nama }}</span>
          </div>
        </div>

        <!-- Kekuatan & Pengembangan -->
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div class="rounded-xl bg-emerald-50 border border-emerald-200 p-4">
            <p class="font-bold text-emerald-700 text-sm mb-2">💪 Kekuatan</p>
            <div class="space-y-1">
              <div v-for="a in getAspekKuat(selectedReport)" :key="a.kode" class="text-xs text-emerald-800">
                ■ {{ a.nama }} ({{ a.level }})
              </div>
              <p v-if="getAspekKuat(selectedReport).length === 0" class="text-xs text-gray-400 italic">Belum ada aspek BSB</p>
            </div>
          </div>
          <div class="rounded-xl bg-amber-50 border border-amber-200 p-4">
            <p class="font-bold text-amber-700 text-sm mb-2">📈 Perlu Dikembangkan</p>
            <div class="space-y-1">
              <div v-for="a in getAspekLemah(selectedReport)" :key="a.kode" class="text-xs text-amber-800">
                ■ {{ a.nama }} ({{ a.level }})
              </div>
              <p v-if="getAspekLemah(selectedReport).length === 0" class="text-xs text-gray-400 italic">Semua aspek sudah baik</p>
            </div>
          </div>
        </div>

        <!-- Catatan Tambahan -->
        <div v-if="selectedReport.catatan_tambahan" class="mt-4 bg-gray-50 rounded-xl p-3">
          <p class="text-xs font-bold text-gray-500 mb-1">Catatan Tambahan</p>
          <p class="text-sm text-gray-700 leading-relaxed">{{ selectedReport.catatan_tambahan }}</p>
        </div>
      </div>
    </div>

    <!-- ─── Modal Form ─── -->
    <div v-if="showModal" class="fixed inset-0 bg-black/50 flex items-start justify-center z-50 p-4 overflow-y-auto">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-2xl p-6 my-6">
        <h2 class="font-bold text-lg text-gray-800 mb-5">
          {{ editingId ? '✏️ Edit Report' : '➕ Buat Report Perkembangan' }}
        </h2>
        <form @submit.prevent="submitReport" class="space-y-4">

          <!-- Pilih Siswa & Periode -->
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">Nama Siswa <span class="text-red-400">*</span></label>
              <select v-model="form.student_id" class="input-field" required>
                <option value="">-- Pilih Siswa --</option>
                <option v-for="s in siswaList" :key="s.id" :value="s.id">
                  {{ s.name }} — {{ s.kelas }}
                </option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">Periode <span class="text-red-400">*</span></label>
              <input v-model="form.periode" type="text" placeholder="Contoh: Mei 2025 / Semester 1 2025" class="input-field" required />
            </div>
          </div>

          <!-- Divider -->
          <div class="border-t border-gray-100 pt-2">
            <p class="text-xs font-bold text-gray-400 uppercase tracking-wide mb-1">
              Penilaian Per Aspek
            </p>
            <div class="flex gap-3 text-xs flex-wrap mb-3">
              <span class="bg-red-100 text-red-700 px-2 py-0.5 rounded font-bold">BB = Belum Berkembang</span>
              <span class="bg-amber-100 text-amber-700 px-2 py-0.5 rounded font-bold">MB = Mulai Berkembang</span>
              <span class="bg-blue-100 text-blue-700 px-2 py-0.5 rounded font-bold">BSH = Berkembang Sesuai Harapan</span>
              <span class="bg-emerald-100 text-emerald-700 px-2 py-0.5 rounded font-bold">BSB = Berkembang Sangat Baik</span>
            </div>
          </div>

          <!-- 7 Aspek Penilaian -->
          <div class="space-y-3">
            <div v-for="aspek in ASPEK_LIST" :key="aspek.key" class="flex items-center gap-3">
              <label class="text-sm font-semibold text-gray-600 w-44 shrink-0">
                {{ aspek.icon }} {{ aspek.nama }}
                <span class="text-xs text-gray-400 block font-normal">Bobot {{ (aspek.bobot * 100).toFixed(0) }}%</span>
              </label>
              <div class="flex gap-2 flex-wrap">
                <button
                  v-for="level in ['BB', 'MB', 'BSH', 'BSB']"
                  :key="level"
                  type="button"
                  @click="form[aspek.key] = LEVEL_MAP[level]"
                  :class="form[aspek.key] === LEVEL_MAP[level]
                    ? getLevelSelected(level)
                    : 'bg-gray-100 text-gray-500 hover:bg-gray-200'"
                  class="px-3 py-1.5 rounded-lg text-xs font-bold transition-all"
                >{{ level }}</button>
              </div>
            </div>
          </div>

          <!-- Catatan Tambahan -->
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">Catatan Tambahan (opsional)</label>
            <textarea
              v-model="form.catatan_tambahan"
              rows="3"
              placeholder="Catatan umum tentang perkembangan anak..."
              class="input-field resize-none text-sm"
            ></textarea>
          </div>

          <!-- Preview Skor -->
          <div v-if="previewSkor" class="bg-gray-50 rounded-xl p-3 border border-gray-200">
            <p class="text-xs font-bold text-gray-500 mb-1">Preview Skor Weighted Score</p>
            <div class="flex items-center gap-3">
              <span class="text-2xl font-black" :class="getStatusColor(previewSkor.status)">
                {{ previewSkor.total.toFixed(2) }} / 4.00
              </span>
              <span class="font-bold text-sm px-3 py-1 rounded-lg" :class="getLevelBadge(previewSkor.status)">
                {{ previewSkor.status }} — {{ getStatusLabel(previewSkor.status) }}
              </span>
              <span class="text-sm text-gray-500">{{ previewSkor.persen.toFixed(1) }}%</span>
            </div>
          </div>

          <!-- Tombol -->
          <div class="flex gap-3 pt-1">
            <button type="submit" :disabled="saving" class="btn-primary flex-1">
              {{ saving ? 'Menyimpan...' : (editingId ? 'Update Report' : 'Simpan Report') }}
            </button>
            <button type="button" @click="closeModal" class="btn-outline flex-1">Batal</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import axios from 'axios'

const API = 'http://localhost:8000'

const reports = ref([])
const siswaList = ref([])
const loadingList = ref(true)
const showModal = ref(false)
const editingId = ref(null)
const saving = ref(false)
const activeTab = ref('list')
const selectedReport = ref(null)

const LEVEL_MAP = { 'BB': 1, 'MB': 2, 'BSH': 3, 'BSB': 4 }
const LEVEL_REVERSE = { 1: 'BB', 2: 'MB', 3: 'BSH', 4: 'BSB' }

const ASPEK_LIST = [
  { key: 'skor_nam', kode: 'NAM', nama: 'Nilai Agama & Moral', icon: '🙏', bobot: 0.20 },
  { key: 'skor_mok', kode: 'MOK', nama: 'Motorik Kasar',       icon: '🏃', bobot: 0.10 },
  { key: 'skor_moh', kode: 'MOH', nama: 'Motorik Halus',       icon: '✏️', bobot: 0.10 },
  { key: 'skor_kog', kode: 'KOG', nama: 'Kognitif',            icon: '🧠', bobot: 0.15 },
  { key: 'skor_bhs', kode: 'BHS', nama: 'Bahasa',              icon: '💬', bobot: 0.15 },
  { key: 'skor_se',  kode: 'SE',  nama: 'Sosial Emosional',    icon: '❤️',  bobot: 0.20 },
  { key: 'skor_sni', kode: 'SNI', nama: 'Seni',                icon: '🎨', bobot: 0.10 },
]

const BOBOT = { skor_nam: 0.20, skor_se: 0.20, skor_kog: 0.15, skor_bhs: 0.15, skor_moh: 0.10, skor_mok: 0.10, skor_sni: 0.10 }

const EMPTY_FORM = () => ({
  student_id: '',
  periode: '',
  skor_nam: 0, skor_mok: 0, skor_moh: 0,
  skor_kog: 0, skor_bhs: 0, skor_se: 0, skor_sni: 0,
  catatan_tambahan: '',
})

const form = ref(EMPTY_FORM())

// Kalkulasi preview skor SAW real-time
const previewSkor = computed(() => {
  const f = form.value
  const skor = [f.skor_nam, f.skor_mok, f.skor_moh, f.skor_kog, f.skor_bhs, f.skor_se, f.skor_sni]
  if (skor.some(s => !s || s === 0)) return null
  const total =
    f.skor_nam * 0.20 + f.skor_se * 0.20 + f.skor_kog * 0.15 +
    f.skor_bhs * 0.15 + f.skor_moh * 0.10 + f.skor_mok * 0.10 + f.skor_sni * 0.10
  const persen = (total / 4.0) * 100
  // Threshold sesuai PDF: 1.0-1.9=BB, 2.0-2.9=MB, 3.0-3.4=BSH, 3.5-4.0=BSB
  let status = total >= 3.5 ? 'BSB' : total >= 3.0 ? 'BSH' : total >= 2.0 ? 'MB' : 'BB'
  return { total, persen, status }
})

// ─── Helpers ─────────────────────────────────────────────────────────────────
function getStatusColor(s) {
  return { 'BSB': 'text-emerald-600', 'BSH': 'text-blue-600', 'MB': 'text-amber-600', 'BB': 'text-red-600' }[s] || 'text-gray-600'
}
function getStatusBg(s) {
  return { 'BSB': 'bg-emerald-100', 'BSH': 'bg-blue-100', 'MB': 'bg-amber-100', 'BB': 'bg-red-100' }[s] || 'bg-gray-100'
}
function getStatusBorderBg(s) {
  return { 'BSB': 'bg-emerald-50 border-emerald-200', 'BSH': 'bg-blue-50 border-blue-200', 'MB': 'bg-amber-50 border-amber-200', 'BB': 'bg-red-50 border-red-200' }[s] || 'bg-gray-50 border-gray-200'
}
function getStatusIcon(s) {
  return { 'BSB': '⭐', 'BSH': '✅', 'MB': '📈', 'BB': '⚠️' }[s] || '❓'
}
function getStatusLabel(s) {
  return { 'BSB': 'Berkembang Sangat Baik', 'BSH': 'Berkembang Sesuai Harapan', 'MB': 'Mulai Berkembang', 'BB': 'Belum Berkembang' }[s] || s
}
function getLevelBadge(l) {
  return { 'BSB': 'bg-emerald-100 text-emerald-700', 'BSH': 'bg-blue-100 text-blue-700', 'MB': 'bg-amber-100 text-amber-700', 'BB': 'bg-red-100 text-red-700' }[l] || 'bg-gray-100 text-gray-600'
}
function getLevelSelected(l) {
  return { 'BSB': 'bg-emerald-500 text-white', 'BSH': 'bg-blue-500 text-white', 'MB': 'bg-amber-500 text-white', 'BB': 'bg-red-500 text-white' }[l] || 'bg-gray-500 text-white'
}
function getLevelIcon(l) {
  return { 'BSB': '⭐', 'BSH': '✅', 'MB': '📈', 'BB': '⚠️' }[l] || '❓'
}
function getContribColor(sxw) {
  if (sxw >= 0.5) return 'text-emerald-600'
  if (sxw >= 0.3) return 'text-blue-600'
  if (sxw >= 0.15) return 'text-amber-600'
  return 'text-red-600'
}

function hitungUsia(birthDate) {
  if (!birthDate) return '-'
  const dob = new Date(birthDate)
  const now = new Date()
  let years = now.getFullYear() - dob.getFullYear()
  let months = now.getMonth() - dob.getMonth()
  if (months < 0) { years--; months += 12 }
  return `${years} tahun ${months} bulan`
}

function getAspekRows(r) {
  return ASPEK_LIST.map(a => {
    const skor = r[a.key]
    const level = LEVEL_REVERSE[skor] || '?'
    const sxw = skor * a.bobot
    return { ...a, skor, level, sxw }
  })
}
function getAspekPerhatian(r) {
  // Sesuai PDF: aspek dengan nilai <= 2 perlu perhatian khusus
  return getAspekRows(r).filter(a => a.skor <= 2)
}
function getAspekKuat(r) {
  return getAspekRows(r).filter(a => a.skor === 4)
}
function getAspekLemah(r) {
  return getAspekRows(r).filter(a => a.skor <= 2)
}

// ─── Actions ─────────────────────────────────────────────────────────────────
function openForm(r = null) {
  if (r) {
    editingId.value = r.id
    form.value = {
      student_id: r.student_id,
      periode: r.periode,
      skor_nam: r.skor_nam,
      skor_mok: r.skor_mok,
      skor_moh: r.skor_moh,
      skor_kog: r.skor_kog,
      skor_bhs: r.skor_bhs,
      skor_se: r.skor_se,
      skor_sni: r.skor_sni,
      catatan_tambahan: r.catatan_tambahan || '',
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

function viewReport(r) {
  selectedReport.value = r
  activeTab.value = 'detail'
}

async function loadReports() {
  loadingList.value = true
  try {
    const res = await axios.get(`${API}/api/reports/`)
    reports.value = res.data
  } catch (e) {
    console.error(e)
  } finally {
    loadingList.value = false
  }
}

async function loadSiswa() {
  try {
    const res = await axios.get(`${API}/api/students/`)
    siswaList.value = res.data
  } catch (e) {
    console.error(e)
  }
}

async function submitReport() {
  // Validasi semua aspek diisi
  const aspekKeys = ['skor_nam', 'skor_mok', 'skor_moh', 'skor_kog', 'skor_bhs', 'skor_se', 'skor_sni']
  for (const k of aspekKeys) {
    if (!form.value[k] || form.value[k] === 0) {
      alert('Semua aspek penilaian harus diisi!')
      return
    }
  }
  saving.value = true
  try {
    if (editingId.value) {
      const res = await axios.put(`${API}/api/reports/${editingId.value}`, form.value)
      if (selectedReport.value?.id === editingId.value) {
        selectedReport.value = res.data
      }
    } else {
      await axios.post(`${API}/api/reports/`, form.value)
    }
    await loadReports()
    closeModal()
  } catch (e) {
    console.error(e)
    alert('Gagal menyimpan report.')
  } finally {
    saving.value = false
  }
}

async function hapusReport(id) {
  if (!confirm('Hapus report ini?')) return
  try {
    await axios.delete(`${API}/api/reports/${id}`)
    if (selectedReport.value?.id === id) {
      selectedReport.value = null
      activeTab.value = 'list'
    }
    await loadReports()
  } catch (e) {
    console.error(e)
  }
}

function printReport() {
  window.print()
}

onMounted(() => {
  loadReports()
  loadSiswa()
})
</script>

<style scoped>
@media print {
  nav, button, .btn-primary, .btn-outline, .btn-danger {
    display: none !important;
  }
}
</style>
