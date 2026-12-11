<template>
  <div class="space-y-6">
    <div class="flex flex-wrap justify-between items-center gap-3">
      <h1 class="text-3xl font-bold tracking-tight">Historial de <span class="text-blue-600">Facturas</span></h1>
      <button @click="fetchInvoices" class="p-2 hover:bg-slate-100 rounded-lg transition text-slate-500">
        <RefreshCw class="w-5 h-5" />
      </button>
    </div>

    <!-- Filters -->
    <div class="card p-4 grid grid-cols-1 md:grid-cols-3 gap-4">
      <div class="space-y-1">
        <label class="text-xs font-bold text-slate-400 uppercase">Método de Pago</label>
        <select v-model="filterMethod" class="input-field">
          <option value="">Todos los métodos</option>
          <option v-for="m in ['Efectivo', 'Tarjeta', 'Transferencia']" :key="m" :value="m">{{ m }}</option>
        </select>
      </div>
      <div class="space-y-1">
        <label class="text-xs font-bold text-slate-400 uppercase">Desde</label>
        <input v-model="filterDateStart" type="date" class="input-field" />
      </div>
      <div class="space-y-1">
        <label class="text-xs font-bold text-slate-400 uppercase">Hasta</label>
        <input v-model="filterDateEnd" type="date" class="input-field" />
      </div>
    </div>

    <!-- Invoices Table -->
    <div class="card overflow-x-auto !p-0">
      <table class="w-full text-left">
        <thead class="bg-slate-50">
          <tr>
            <th class="p-4 font-semibold text-slate-600">Factura #</th>
            <th class="p-4 font-semibold text-slate-600">Fecha</th>
            <th class="p-4 font-semibold text-slate-600">Método</th>
            <th class="p-4 font-semibold text-slate-600">Total</th>
            <th class="p-4 font-semibold text-slate-600 text-center">Acciones</th>
          </tr>
        </thead>
        <tbody>
          <template v-for="inv in filteredInvoices" :key="inv.id">
            <tr class="border-b border-slate-100 hover:bg-slate-50 transition group cursor-pointer" @click="toggleDetails(inv.id)">
              <td class="p-4 font-bold text-slate-900">
                <div class="flex items-center gap-2">
                  <ChevronRight :class="['w-4 h-4 transition-transform', expandedId === inv.id ? 'rotate-90 text-blue-600' : 'text-slate-300']" />
                  {{ inv.id }}
                </div>
              </td>
              <td class="p-4 text-slate-600">
                <div class="flex items-center gap-2">
                  <Calendar class="w-4 h-4 text-slate-400" />
                  {{ new Date(inv.date).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' }) }}
                </div>
              </td>
              <td class="p-4">
                <span class="px-2 py-1 rounded-full text-xs font-bold bg-slate-100 text-slate-700">{{ inv.payment_method }}</span>
              </td>
              <td class="p-4 font-black text-slate-900">{{ formatCurrency(inv.total_amount) }}</td>
              <td class="p-4">
                <div class="flex justify-center gap-2">
                  <button @click.stop="printInvoice(inv)" class="p-2 bg-blue-50 text-blue-600 rounded-lg transition-all flex items-center gap-2 text-xs font-bold hover:bg-blue-600 hover:text-white border border-blue-100 shadow-sm">
                    <Printer class="w-4 h-4" />
                    RE-IMPRIMIR
                  </button>
                </div>
              </td>
            </tr>
            <!-- Accordion Details -->
            <tr v-if="expandedId === inv.id" class="bg-slate-50/50">
              <td colspan="5" class="p-0 border-b border-slate-100">
                <div class="p-6 bg-gradient-to-b from-slate-50 to-white">
                  <div class="max-w-2xl mx-auto space-y-4">
                    <h3 class="text-xs font-black text-slate-400 uppercase tracking-widest mb-2">Detalles de los Productos</h3>
                    <div class="space-y-2">
                      <div v-for="detail in inv.details" :key="detail.id" class="flex justify-between items-center p-3 bg-white border border-slate-200 rounded-xl shadow-sm">
                        <div class="flex flex-col">
                          <span class="font-bold text-slate-800">{{ detail.product_name || `Producto #${detail.product_id}` }}</span>
                          <span class="text-xs text-slate-500">{{ detail.quantity }} unidades x {{ formatCurrency(detail.unit_price) }}</span>
                        </div>
                        <div class="text-right font-black text-slate-900">
                          {{ formatCurrency(detail.quantity * detail.unit_price) }}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </td>
            </tr>
          </template>
          <tr v-if="!filteredInvoices.length">
            <td colspan="5" class="p-12 text-center text-slate-400 italic">No se encontraron facturas con estos filtros</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { Printer, Calendar, RefreshCw, ChevronRight } from 'lucide-vue-next'
const config = useRuntimeConfig()

const invoices = ref([])
const filterMethod = ref('')
const filterDateStart = ref('')
const filterDateEnd = ref('')
const expandedId = ref(null)

const formatCurrency = (val) => {
    return new Intl.NumberFormat('es-CO', { 
        style: 'currency', 
        currency: 'COP', 
        minimumFractionDigits: 0 
    }).format(val || 0)
}

const toggleDetails = (id) => {
    expandedId.value = expandedId.value === id ? null : id
}

const fetchInvoices = async () => {
  const { data } = await useFetch(`${config.public.apiBase}/sales/history`, { credentials: 'include' })
  invoices.value = data.value || []
}

onMounted(fetchInvoices)

const filteredInvoices = computed(() => {
  return invoices.value.filter(inv => {
    const matchesMethod = !filterMethod.value || inv.payment_method === filterMethod.value
    
    let matchesDate = true
    const invDate = new Date(inv.date).toISOString().split('T')[0]
    if (filterDateStart.value && invDate < filterDateStart.value) matchesDate = false
    if (filterDateEnd.value && invDate > filterDateEnd.value) matchesDate = false
    
    return matchesMethod && matchesDate
  })
})

const printInvoice = (invoice) => {
    window.open(`${config.public.apiBase}/sales/${invoice.id}/pdf`, '_blank')
}
</script>
