<template>
  <div class="max-w-4xl mx-auto px-4 py-8">
    <div class="mb-6">
      <h1 class="text-2xl font-extrabold text-gray-800">📋 RPP Mingguan</h1>
      <p class="text-gray-500 text-sm mt-1">Rencana Pelaksanaan Pembelajaran per minggu</p>
    </div>

    <!-- Pilih Rentang Minggu -->
    <div class="card mb-6">
      <label class="block text-sm font-bold text-gray-600 mb-3">📅 Pilih Minggu</label>
      <div class="flex gap-3 items-center flex-wrap">
        <div class="flex flex-col gap-1">
          <span class="text-xs text-gray-400 font-semibold">Tanggal Mulai</span>
          <input type="date" v-model="selectedMulai" @change="loadRPP" class="input-field max-w-[180px]" />
        </div>
        <div class="text-gray-400 font-bold mt-4">—</div>
        <div class="flex flex-col gap-1">
          <span class="text-xs text-gray-400 font-semibold">Tanggal Selesai</span>
          <input type="date" v-model="selectedSelesai" @change="loadRPP" class="input-field max-w-[180px]" />
        </div>
        <button @click="setMingguIni" class="btn-outline text-sm mt-4">Minggu Ini</button>
      </div>
      <p v-if="selectedMulai && selectedSelesai" class="text-sm text-amber-600 font-medium mt-2">
        {{ formatDate(selectedMulai) }} — {{ formatDate(selectedSelesai) }}
      </p>
    </div>

    <!-- Loading -->
    <div v-if="loading" class="text-center py-12 text-gray-400">
      <div class="text-4xl mb-2">⏳</div><p>Memuat RPP...</p>
    </div>

    <div v-else>
      <!-- Status mode -->
      <div
        :class="existingRPP ? 'bg-emerald-50 border-emerald-200 text-emerald-700' : 'bg-amber-50 border-amber-200 text-amber-700'"
        class="border rounded-xl px-4 py-3 text-sm font-medium mb-4 flex items-center gap-2"
      >
        <span v-if="existingRPP">✅ RPP untuk minggu ini sudah ada — kamu sedang mengedit.</span>
        <span v-else>📝 Belum ada RPP untuk minggu ini — buat baru.</span>
      </div>

      <!-- Form RPP -->
      <div class="card border-2 border-amber-100">
        <form @submit.prevent="submitRPP" class="space-y-5">

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">Tema <span class="text-red-400">*</span></label>
              <input v-model="form.tema" type="text" placeholder="Contoh: Keluarga" class="input-field" required />
            </div>
            <div>
              <label class="block text-sm font-semibold text-gray-600 mb-1">Sub Tema <span class="text-red-400">*</span></label>
              <input v-model="form.sub_tema" type="text" placeholder="Contoh: Anggota Keluarga" class="input-field" required />
            </div>
          </div>

          <!-- Karakter -->
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">
              🌟 Karakter
              <span class="text-xs text-gray-400 font-normal ml-1">Nilai karakter yang dikembangkan minggu ini</span>
            </label>
            <input
              v-model="form.karakter"
              type="text"
              placeholder="Contoh: Jujur, Disiplin, Toleransi, Tanggung Jawab..."
              class="input-field"
            />
          </div>

          <!-- Kegiatan Pembuka -->
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">
              <span class="inline-flex w-6 h-6 bg-amber-400 text-white rounded-full text-xs items-center justify-center mr-1 font-bold">1</span>
              Kegiatan Pembuka <span class="text-red-400">*</span>
            </label>
            <textarea
              v-model="form.kegiatan_pembuka" rows="3"
              placeholder="Contoh: Salam, doa, absen, bernyanyi lagu selamat pagi..."
              class="input-field resize-none" required
            ></textarea>
          </div>

          <!-- Kegiatan Inti -->
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">
              <span class="inline-flex w-6 h-6 bg-emerald-500 text-white rounded-full text-xs items-center justify-center mr-1 font-bold">2</span>
              Kegiatan Inti <span class="text-red-400">*</span>
            </label>
            <textarea
              v-model="form.kegiatan_inti" rows="4"
              placeholder="Contoh: Menggambar anggota keluarga, mewarnai, bercerita tentang keluarga..."
              class="input-field resize-none" required
            ></textarea>
          </div>

          <!-- Kegiatan Penutup -->
          <div>
            <label class="block text-sm font-semibold text-gray-600 mb-1">
              <span class="inline-flex w-6 h-6 bg-blue-500 text-white rounded-full text-xs items-center justify-center mr-1 font-bold">3</span>
              Kegiatan Penutup <span class="text-red-400">*</span>
            </label>
            <textarea
              v-model="form.kegiatan_penutup" rows="3"
              placeholder="Contoh: Recalling kegiatan hari ini, doa pulang, salam..."
              class="input-field resize-none" required
            ></textarea>
          </div>

          <div class="flex gap-3 pt-2">
            <button type="submit" :disabled="saving" class="btn-primary px-8">
              {{ saving ? 'Menyimpan...' : (existingRPP ? '💾 Update RPP' : '💾 Simpan RPP') }}
            </button>
            <button v-if="existingRPP" type="button" @click="hapusRPP" class="btn-danger">
              🗑️ Hapus
            </button>
          </div>

          <div v-if="successMsg" class="bg-emerald-50 border border-emerald-200 text-emerald-700 rounded-lg px-4 py-3 text-sm">
            ✅ {{ successMsg }}
          </div>
        </form>
      </div>

      <!-- Riwayat RPP Mingguan -->
      <div class="mt-8">
        <h2 class="text-lg font-bold text-gray-700 mb-4">📚 Riwayat RPP Mingguan</h2>
        <div v-if="riwayat.length === 0" class="text-center py-8 text-gray-400 card">
          Belum ada riwayat RPP Mingguan.
        </div>
        <div v-else class="space-y-3">
          <div
            v-for="r in riwayat" :key="r.id"
            @click="selectRPP(r)"
            :class="existingRPP?.id === r.id ? 'border-amber-400 bg-amber-50' : 'border-gray-100 hover:bg-gray-50'"
            class="card border-2 cursor-pointer transition-all p-4"
          >
            <div class="flex items-start justify-between gap-2 flex-wrap">
              <div class="flex-1">
                <p class="font-bold text-gray-800">{{ r.tema }}
                  <span class="text-gray-400 font-normal"> — {{ r.sub_tema }}</span>
                </p>
                <p v-if="r.karakter" class="text-xs text-amber-700 bg-amber-50 inline-block px-2 py-0.5 rounded-full mt-1 font-semibold">
                  🌟 {{ r.karakter }}
                </p>
              </div>
              <div class="text-right shrink-0">
                <span class="text-xs bg-amber-100 text-amber-700 px-2 py-1 rounded-full font-semibold block">
                  {{ formatDate(r.tanggal_mulai) }}
                </span>
                <span class="text-xs text-gray-400 block mt-0.5">
                  s/d {{ formatDate(r.tanggal_selesai) }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import axios from 'axios'

const API = 'http://localhost:8000'

// Hitung default minggu ini (Senin - Jumat)
function getMingguIni() {
  const now = new Date()
  const day = now.getDay() // 0=Min, 1=Sen, ...
  const diffToMon = day === 0 ? -6 : 1 - day
  const mon = new Date(now)
  mon.setDate(now.getDate() + diffToMon)
  const fri = new Date(mon)
  fri.setDate(mon.getDate() + 4)
  return {
    mulai: mon.toISOString().split('T')[0],
    selesai: fri.toISOString().split('T')[0],
  }
}

const mingguIni = getMingguIni()
const selectedMulai = ref(mingguIni.mulai)
const selectedSelesai = ref(mingguIni.selesai)
const existingRPP = ref(null)
const loading = ref(true)
const saving = ref(false)
const successMsg = ref('')
const riwayat = ref([])

const EMPTY_FORM = () => ({
  tema: '', sub_tema: '', karakter: '',
  kegiatan_pembuka: '', kegiatan_inti: '', kegiatan_penutup: '',
  tanggal_mulai: selectedMulai.value,
  tanggal_selesai: selectedSelesai.value,
})
const form = ref(EMPTY_FORM())

function setMingguIni() {
  const m = getMingguIni()
  selectedMulai.value = m.mulai
  selectedSelesai.value = m.selesai
  loadRPP()
}

function formatDate(d) {
  if (!d) return ''
  return new Date(d + 'T00:00:00').toLocaleDateString('id-ID', {
    day: 'numeric', month: 'short', year: 'numeric'
  })
}

function selectRPP(r) {
  selectedMulai.value = r.tanggal_mulai
  selectedSelesai.value = r.tanggal_selesai
  loadRPP()
}

async function loadRPP() {
  loading.value = true
  existingRPP.value = null
  try {
    const [allRes] = await Promise.all([
      axios.get(`${API}/api/rpp/`),
    ])
    riwayat.value = allRes.data
    // Cari RPP yang cocok dengan tanggal_mulai
    const found = allRes.data.find(r => r.tanggal_mulai === selectedMulai.value)
    if (found) {
      existingRPP.value = found
      form.value = {
        tema: found.tema,
        sub_tema: found.sub_tema,
        karakter: found.karakter || '',
        kegiatan_pembuka: found.kegiatan_pembuka,
        kegiatan_inti: found.kegiatan_inti,
        kegiatan_penutup: found.kegiatan_penutup,
        tanggal_mulai: found.tanggal_mulai,
        tanggal_selesai: found.tanggal_selesai,
      }
    } else {
      form.value = {
        ...EMPTY_FORM(),
        tanggal_mulai: selectedMulai.value,
        tanggal_selesai: selectedSelesai.value,
      }
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function submitRPP() {
  saving.value = true
  successMsg.value = ''
  const payload = {
    tanggal_mulai: selectedMulai.value,
    tanggal_selesai: selectedSelesai.value,
    tema: form.value.tema,
    sub_tema: form.value.sub_tema,
    karakter: form.value.karakter || null,
    kegiatan_pembuka: form.value.kegiatan_pembuka,
    kegiatan_inti: form.value.kegiatan_inti,
    kegiatan_penutup: form.value.kegiatan_penutup,
  }
  try {
    if (existingRPP.value) {
      await axios.put(`${API}/api/rpp/${existingRPP.value.id}`, payload)
      successMsg.value = 'RPP Mingguan berhasil diperbarui!'
    } else {
      await axios.post(`${API}/api/rpp/`, payload)
      successMsg.value = 'RPP Mingguan berhasil disimpan!'
    }
    await loadRPP()
    setTimeout(() => successMsg.value = '', 3000)
  } catch (e) {
    console.error(e)
    alert('Gagal menyimpan RPP.')
  } finally {
    saving.value = false
  }
}

async function hapusRPP() {
  if (!existingRPP.value || !confirm('Hapus RPP Mingguan ini?')) return
  try {
    await axios.delete(`${API}/api/rpp/${existingRPP.value.id}`)
    existingRPP.value = null
    form.value = {
      ...EMPTY_FORM(),
      tanggal_mulai: selectedMulai.value,
      tanggal_selesai: selectedSelesai.value,
    }
    await loadRPP()
  } catch (e) {
    console.error(e)
  }
}

onMounted(loadRPP)
</script>
