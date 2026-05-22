<template>
  <div class="space-y-8">
    <div class="flex justify-between items-center">
      <h1 class="text-3xl font-bold tracking-tight">Dashboard de <span class="text-blue-600">Inteligencia</span></h1>
      <div class="flex gap-2 text-slate-500 text-sm font-medium bg-white px-4 py-2 rounded-lg border border-slate-200">
        <Calendar class="w-4 h-4" />
        Hoy: {{ new Date().toLocaleDateString() }}
      </div>
    </div>

    <!-- Summary Widgets -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      <div class="card border-l-4 border-blue-600 bg-white">
        <div class="flex justify-between items-start">
          <div>
            <p class="text-slate-500 text-sm font-bold uppercase tracking-wider">Ventas Totales</p>
            <h2 class="text-3xl font-black text-slate-900 mt-2">{{ formatCurrency(summary.total_sales) }}</h2>
          </div>
          <div class="p-3 bg-blue-50 rounded-xl text-blue-600">
            <TrendingUp class="w-6 h-6" />
          </div>
        </div>
      </div>

      <div class="card border-l-4 border-purple-600 bg-white">
        <div class="flex justify-between items-start">
          <div>
            <p class="text-slate-500 text-sm font-bold uppercase tracking-wider">Utilidad Neta</p>
            <h2 class="text-3xl font-black text-slate-900 mt-2">{{ formatCurrency(summary.total_profit) }}</h2>
          </div>
          <div class="p-3 bg-purple-50 rounded-xl text-purple-600">
            <TrendingUp class="w-6 h-6" />
          </div>
        </div>
      </div>
      
      <div class="card border-l-4 border-green-600 bg-white">
        <div class="flex justify-between items-start">
          <div>
            <p class="text-slate-500 text-sm font-bold uppercase tracking-wider">Total Productos</p>
            <h2 class="text-3xl font-black text-slate-900 mt-2">{{ summary.total_products }}</h2>
          </div>
          <div class="p-3 bg-green-50 rounded-xl text-green-600">
            <Package class="w-6 h-6" />
          </div>
        </div>
      </div>

      <div class="card border-l-4 border-red-600 bg-white">
        <div class="flex justify-between items-start">
          <div>
            <p class="text-slate-500 text-sm font-bold uppercase tracking-wider">Stock Crítico (<5)</p>
            <h2 class="text-3xl font-black text-slate-900 mt-2">{{ summary.low_stock_count }}</h2>
          </div>
          <div class="p-3 bg-red-50 rounded-xl text-red-600">
            <AlertTriangle class="w-6 h-6" />
          </div>
        </div>
      </div>
    </div>

    <div class="grid lg:grid-cols-2 gap-8">
      <!-- Pareto Chart -->
      <div class="card">
        <div class="flex justify-between items-center mb-6">
          <h3 class="text-xl font-bold text-slate-900 flex items-center gap-2">
            <PieChart class="w-5 h-5 text-blue-600" />
            Análisis de Pareto (80/20)
          </h3>
          <span class="text-xs font-bold text-slate-400 uppercase tracking-widest bg-slate-100 px-2 py-1 rounded">Utilidad Neta</span>
        </div>
        
        <div class="h-[400px]">
          <Bar v-if="chartData.labels.length" :data="chartData" :options="chartOptions" />
          <div v-else class="h-full flex items-center justify-center text-slate-400 italic">No hay suficientes datos para el análisis</div>
        </div>
      </div>

      <!-- Top Performers List -->
      <div class="card">
        <h3 class="text-xl font-bold text-slate-900 mb-6 flex items-center gap-2">
          <Star class="w-5 h-5 text-yellow-500" />
          Top 20% Productos (Pareto)
        </h3>
        <div class="space-y-4">
          <div v-for="(p, i) in pareto.top_performers" :key="p.name" class="flex items-center gap-4 group">
            <div class="w-8 h-8 rounded-full bg-slate-100 flex items-center justify-center font-bold text-slate-500 text-sm group-hover:bg-blue-600 group-hover:text-white transition">
              {{ i + 1 }}
            </div>
            <div class="flex-grow">
              <p class="font-bold text-slate-900">{{ p.name }}</p>
              <div class="w-full bg-slate-100 h-1.5 rounded-full mt-1 overflow-hidden">
                <div class="bg-blue-600 h-full transition-all" :style="{ width: p.cum_percentage + '%' }"></div>
              </div>
            </div>
            <div class="text-right">
              <p class="font-bold text-blue-600">{{ formatCurrency(p.utility) }}</p>
              <p class="text-xs text-slate-400">{{ p.cum_percentage.toFixed(1) }}% total</p>
            </div>
          </div>
          <div v-if="!pareto.top_performers?.length" class="text-slate-400 italic text-center py-8">
            Realiza ventas para ver tus productos estrella
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { TrendingUp, Package, AlertTriangle, PieChart, Star, Calendar } from 'lucide-vue-next'
import { Bar } from 'vue-chartjs'
import { Chart as ChartJS, Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale, PointElement, LineElement, LineController, BarController } from 'chart.js'

ChartJS.register(Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale, PointElement, LineElement, LineController, BarController)

const summary = ref({
  total_sales: 0,
  total_products: 0,
  low_stock_count: 0,
  total_profit: 0
})
const pareto = ref({ pareto_data: [], top_performers: [] })

const formatCurrency = (val) => {
    return new Intl.NumberFormat('es-CO', { 
        style: 'currency', 
        currency: 'COP', 
        minimumFractionDigits: 0 
    }).format(val || 0)
}

onMounted(async () => {
  try {
    const [sumRes, parRes] = await Promise.all([
      $fetch('/api/analytics/summary', { credentials: 'include' }),
      $fetch('/api/analytics/pareto', { credentials: 'include' })
    ])
    if (sumRes) summary.value = { ...sumRes }
    if (parRes) pareto.value = { ...parRes }
  } catch (e) {
    console.error('Error fetching dashboard data:', e)
  }
})

const chartData = computed(() => ({
  labels: (pareto.value.pareto_data || []).map(d => d.name),
  datasets: [
    {
      label: 'Utilidad ($)',
      data: (pareto.value.pareto_data || []).map(d => d.utility),
      backgroundColor: '#3b82f6',
      borderRadius: 4,
      type: 'bar',
      order: 2
    },
    {
      label: '% Acumulado',
      data: pareto.value.pareto_data.map(d => d.cum_percentage),
      borderColor: '#f59e0b',
      borderWidth: 3,
      pointBackgroundColor: '#f59e0b',
      fill: false,
      type: 'line',
      yAxisID: 'y1',
      order: 1
    }
  ]
}))

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  scales: {
    y: {
      beginAtZero: true,
      title: { display: true, text: 'Utilidad ($)' }
    },
    y1: {
      beginAtZero: true,
      max: 100,
      position: 'right',
      title: { display: true, text: '% Acumulado' },
      grid: { drawOnChartArea: false }
    }
  },
  plugins: {
    legend: { position: 'top' }
  }
}
</script>
