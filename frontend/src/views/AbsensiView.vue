<template>
  <div class="max-w-5xl mx-auto px-4 py-8">
    <div class="flex items-center justify-between mb-6">
      <div>
        <h1 class="text-2xl font-extrabold text-gray-800">📅 Absensi Harian</h1>
        <p class="text-gray-500 text-sm mt-1">Input kehadiran siswa per tanggal</p>
      </div>
    </div>

    <!-- Tab -->
    <div class="flex gap-2 mb-6 border-b border-gray-200">
      <button
        @click="activeTab = 'input'"
        :class="activeTab === 'input' ? 'border-b-2 border-amber-500 text-amber-600 font-bold' : 'text-gray-500 hover:text-gray-700'"
        class="px-4 py-2 text-sm transition-colors"
      >📝 Input Absensi</button>
      <button
        @click="activeTab = 'rekap'; loadStats()"
        :class="activeTab === 'rekap' ? 'border-b-2 border-amber-500 text-amber-600 font-bold' : 'text-gray-500 hover:text-gray-700'"
        class="px-4 py-2 text-sm transition-colors"
      >📊 Rekap Kehadiran</button>
    </div>

    <!-- ─── TAB: INPUT ABSENSI ─── -->
    <div v-if="activeTab === 'input'">
      <!-- Pilih Tanggal -->
      <div class="card mb-6">
        <label class="block text-sm font-semibold text-gray-600 mb-2">Pilih Tanggal</label>
        <div class="flex gap-3 items-center flex-wrap">
          <input type="date" v-model="selectedDate" class="input-field max-w-xs" @change="loadData" />
          <span class="text-sm text-gray-500">{{ formattedDate }}</span>
        </div>
      </div>

      <!-- Loading -->
      <div v-if="loading" class="text-center py-12 text-gray-400">
        <div class="text-4xl mb-2">⏳</div><p>Memuat data siswa...</p>
      </div>

      <!-- Tidak ada siswa -->
      <div v-else-if="siswaList.length === 0" class="card text-center py-12 text-gray-400">
        <div class="text-4xl mb-2">👥</div>
        <p>Belum ada data siswa. Tambahkan siswa terlebih dahulu.</p>
      </div>

      <!-- Tabel Absensi -->
      <div v-else class="card">
        <div class="flex items-center justify-between mb-4 flex-wrap gap-2">
          <h2 class="font-bold text-gray-700">Daftar Siswa ({{ siswaList.length }} orang)</h2>
          <div class="flex gap-2 text-xs">
            <span class="badge-hadir">Hadir: {{ countStatus('Hadir') }}</span>
            <span class="badge-izin">Izin: {{ countStatus('Izin') }}</span>
            <span class="badge-sakit">Sakit: {{ countStatus('Sakit') }}</span>
          </div>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead>
              <tr class="border-b border-gray-100">
                <th class="text-left py-3 px-2 text-sm font-semibold text-gray-600">No</th>
                <th class="text-left py-3 px-2 text-sm font-semibold text-gray-600">Nama Siswa</th>
                <th class="text-left py-3 px-2 text-sm font-semibold text-gray-600">Kelas</th>
                <th class="text-left py-3 px-2 text-sm font-semibold text-gray-600">Status Kehadiran</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(siswa, idx) in siswaList" :key="siswa.id" class="border-b border-gray-50 hover:bg-amber-50 transition-colors">
                <td class="py-3 px-2 text-sm text-gray-500">{{ idx + 1 }}</td>
                <td class="py-3 px-2 font-medium text-gray-800">{{ siswa.name }}</td>
                <td class="py-3 px-2 text-sm text-gray-500">{{ siswa.kelas }}</td>
                <td class="py-3 px-2">
                  <div class="flex gap-2">
                    <button
                      v-for="status in ['Hadir', 'Izin', 'Sakit']" :key="status"
                      @click="setStatus(siswa.id, status)"
                      :class="[
                        absensi[siswa.id] === status ? getActiveBadge(status) : 'bg-gray-100 text-gray-500 hover:bg-gray-200',
                        'text-xs font-semibold px-3 py-1.5 rounded-full transition-all cursor-pointer'
                      ]"
                    >{{ status }}</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="mt-6 flex justify-end">
          <button @click="submitAbsensi" :disabled="submitting" class="btn-primary px-8">
            {{ submitting ? 'Menyimpan...' : '💾 Simpan Absensi' }}
          </button>
        </div>
        <div v-if="successMsg" class="mt-4 bg-emerald-50 border border-emerald-200 text-emerald-700 rounded-lg px-4 py-3 text-sm">
          ✅ {{ successMsg }}
        </div>
      </div>
    </div>

    <!-- ─── TAB: REKAP KEHADIRAN ─── -->
    <div v-if="activeTab === 'rekap'">
      <div v-if="loadingStats" class="text-center py-12 text-gray-400">
        <div class="text-4xl mb-2">⏳</div><p>Menghitung statistik...</p>
      </div>
      <div v-else-if="!statsData || statsData.students.length === 0" class="card text-center py-12 text-gray-400">
        <div class="text-4xl mb-2">📊</div>
        <p>Belum ada data absensi untuk dihitung.</p>
      </div>
      <div v-else class="card">
        <h2 class="font-bold text-gray-700 mb-4">Rekap Kehadiran Seluruh Siswa</h2>
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead>
              <tr class="border-b-2 border-amber-100">
                <th class="text-left py-3 px-3 text-sm font-semibold text-gray-600">Nama</th>
                <th class="text-center py-3 px-2 text-sm font-semibold text-emerald-600">Hadir</th>
                <th class="text-center py-3 px-2 text-sm font-semibold text-blue-600">Izin</th>
                <th class="text-center py-3 px-2 text-sm font-semibold text-red-600">Sakit</th>
                <th class="text-center py-3 px-2 text-sm font-semibold text-gray-600">Total</th>
                <th class="text-left py-3 px-3 text-sm font-semibold text-gray-600">% Kehadiran</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="s in statsData.students" :key="s.student_id" class="border-b border-gray-50 hover:bg-amber-50 transition-colors">
                <td class="py-4 px-3 font-semibold text-gray-800">{{ s.murid_name }}</td>
                <td class="py-4 px-2 text-center">
                  <span class="badge-hadir">{{ s.hadir }}</span>
                </td>
                <td class="py-4 px-2 text-center">
                  <span class="badge-izin">{{ s.izin }}</span>
                </td>
                <td class="py-4 px-2 text-center">
                  <span class="badge-sakit">{{ s.sakit }}</span>
                </td>
                <td class="py-4 px-2 text-center text-sm text-gray-500 font-medium">{{ s.total }}</td>
                <td class="py-4 px-3">
                  <div class="flex items-center gap-2">
                    <div class="flex-1 bg-gray-100 rounded-full h-2.5">
                      <div
                        :class="getPersenColor(s.persen_hadir)"
                        class="h-2.5 rounded-full transition-all duration-500"
                        :style="{ width: s.persen_hadir + '%' }"
                      ></div>
                    </div>
                    <span :class="getPersenTextColor(s.persen_hadir)" class="text-sm font-bold w-14 text-right">
                      {{ s.persen_hadir }}%
                    </span>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const API = 'http://localhost:8000'
const activeTab = ref('input')
const selectedDate = ref(new Date().toISOString().split('T')[0])
const siswaList = ref([])
const absensi = ref({})
const loading = ref(true)
const submitting = ref(false)
const successMsg = ref('')
const statsData = ref(null)
const loadingStats = ref(false)

const formattedDate = computed(() =>
  new Date(selectedDate.value + 'T00:00:00').toLocaleDateString('id-ID', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })
)

function getActiveBadge(status) {
  return { Hadir: 'bg-emerald-500 text-white', Izin: 'bg-blue-500 text-white', Sakit: 'bg-red-500 text-white' }[status]
}
function countStatus(status) { return Object.values(absensi.value).filter(s => s === status).length }
function setStatus(id, status) { absensi.value[id] = status }

function getPersenColor(persen) {
  if (persen >= 80) return 'bg-emerald-500'
  if (persen >= 60) return 'bg-amber-400'
  return 'bg-red-400'
}
function getPersenTextColor(persen) {
  if (persen >= 80) return 'text-emerald-600'
  if (persen >= 60) return 'text-amber-600'
  return 'text-red-600'
}

async function loadData() {
  loading.value = true
  try {
    const [siswaRes, absensiRes] = await Promise.all([
      axios.get(`${API}/api/students/`),
      axios.get(`${API}/api/attendance/?date=${selectedDate.value}`)
    ])
    siswaList.value = siswaRes.data
    const existing = {}
    absensiRes.data.forEach(a => { existing[a.student_id] = a.status })
    absensi.value = existing
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

async function loadStats() {
  loadingStats.value = true
  try {
    const res = await axios.get(`${API}/api/attendance/stats-all`)
    statsData.value = res.data
  } catch (e) { console.error(e) }
  finally { loadingStats.value = false }
}

async function submitAbsensi() {
  submitting.value = true
  successMsg.value = ''
  try {
    const promises = siswaList.value
      .filter(s => absensi.value[s.id])
      .map(s => axios.post(`${API}/api/attendance/`, {
        student_id: s.id, date: selectedDate.value, status: absensi.value[s.id]
      }))
    await Promise.all(promises)
    successMsg.value = `Absensi ${selectedDate.value} berhasil disimpan!`
    setTimeout(() => successMsg.value = '', 3000)
  } catch (e) { console.error(e) }
  finally { submitting.value = false }
}

onMounted(loadData)
</script>
