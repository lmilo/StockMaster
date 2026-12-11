<template>
  <div class="grid lg:grid-cols-3 gap-8">
    <!-- Left: Product Selection -->
    <div class="lg:col-span-2 space-y-6 min-w-0">
      <div class="flex flex-wrap justify-between items-center gap-3">
        <h1 class="text-3xl font-bold tracking-tight">Nueva <span class="text-blue-600">Venta</span></h1>
        <div class="text-slate-500 font-medium">Factura #{{ nextInvoiceId }}</div>
      </div>

      <div class="card p-6 space-y-4">
        <label class="block text-sm font-bold text-slate-700">Escanear o Buscar Producto</label>
        <BarcodeScanner @found="addToCartFromScanner" />
        
        <div class="relative mt-4">
          <Search class="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 w-5 h-5" />
          <input 
            v-model="search" 
            type="text" 
            class="input-field !pl-10" 
            placeholder="Buscar por nombre..." 
            @input="handleSearch"
          />
          <!-- Search Results Dropdown -->
          <div v-if="searchResults.length" class="absolute z-50 w-full mt-1 bg-white border border-slate-200 rounded-lg shadow-xl overflow-hidden">
            <div 
              v-for="p in searchResults" 
              :key="p.id" 
              @click="addToCart(p)"
              class="p-3 hover:bg-slate-50 cursor-pointer flex justify-between items-center border-b border-slate-50 last:border-0"
            >
              <div>
                <p class="font-bold text-slate-900">{{ p.name }}</p>
                <p class="text-xs text-slate-500">{{ p.barcode }}</p>
              </div>
              <div class="text-right">
                <p class="font-bold text-blue-600">{{ formatCurrency(p.sale_price) }}</p>
                <p class="text-xs" :class="p.stock <= 5 ? 'text-red-500' : 'text-slate-400'">Stock: {{ p.stock }}</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Cart Table -->
      <div class="card !p-0 overflow-x-auto">
        <table class="w-full">
          <thead class="bg-slate-50 border-b border-slate-100">
            <tr>
              <th class="p-4 text-left font-semibold text-slate-600">Producto</th>
              <th class="p-4 text-center font-semibold text-slate-600">Cantidad</th>
              <th class="p-4 text-right font-semibold text-slate-600">Precio</th>
              <th class="p-4 text-right font-semibold text-slate-600">Subtotal</th>
              <th class="p-4 text-center font-semibold text-slate-600"></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in cart" :key="item.id" class="border-b border-slate-50">
              <td class="p-4">
                <p class="font-bold text-slate-900">{{ item.name }}</p>
                <p class="text-xs text-slate-500">Stock: {{ item.stock }}</p>
              </td>
              <td class="p-4">
                <div class="flex items-center justify-center gap-3">
                  <button @click="updateQty(item, -1)" class="p-1 hover:bg-slate-100 rounded text-slate-400">-</button>
                  <span class="font-bold w-8 text-center">{{ item.qty }}</span>
                  <button @click="updateQty(item, 1)" class="p-1 hover:bg-slate-100 rounded text-slate-400">+</button>
                </div>
              </td>
              <td class="p-4 text-right text-slate-600">{{ formatCurrency(item.sale_price) }}</td>
              <td class="p-4 text-right font-bold text-slate-900">{{ formatCurrency(item.qty * item.sale_price) }}</td>
              <td class="p-4 text-center">
                <button @click="removeFromCart(item)" class="text-red-400 hover:text-red-600"><Trash2 class="w-4 h-4" /></button>
              </td>
            </tr>
            <tr v-if="!cart.length">
              <td colspan="5" class="p-12 text-center text-slate-400 italic">No hay productos en la venta</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Right: Summary and Payment -->
    <div class="space-y-6">
      <div class="card p-8 bg-slate-900 text-white border-0 shadow-2xl sticky top-24">
        <h2 class="text-xl font-bold mb-6 border-b border-slate-700 pb-4">Resumen de Venta</h2>
        
        <div class="space-y-4 mb-8">
          <div class="flex justify-between text-slate-400">
            <span>Subtotal</span>
            <span>{{ formatCurrency(subtotal) }}</span>
          </div>
          <div class="flex justify-between text-slate-400">
            <span>Impuestos (0%)</span>
            <span>$0.00</span>
          </div>
          <div class="flex justify-between text-2xl font-bold pt-4 border-t border-slate-700">
            <span>Total</span>
            <span class="text-blue-400">{{ formatCurrency(total) }}</span>
          </div>
        </div>

        <div class="space-y-4">
          <label class="block text-sm font-bold text-slate-400 uppercase tracking-wider">Método de Pago</label>
          <div class="grid grid-cols-1 gap-2">
            <button 
              v-for="m in ['Efectivo', 'Tarjeta', 'Transferencia']" 
              :key="m"
              @click="paymentMethod = m"
              :class="['p-3 rounded-lg border text-left flex justify-between items-center transition', paymentMethod === m ? 'bg-blue-600 border-blue-400' : 'bg-slate-800 border-slate-700 hover:bg-slate-700']"
            >
              <span>{{ m }}</span>
              <Check v-if="paymentMethod === m" class="w-4 h-4" />
            </button>
          </div>
        </div>

        <button 
          @click="completeSale" 
          :disabled="!cart.length || loading" 
          class="btn-primary w-full mt-8 py-4 text-lg shadow-blue-500/20 shadow-2xl flex justify-center items-center gap-3 disabled:opacity-50 disabled:hover:scale-100"
        >
          <Loader2 v-if="loading" class="w-6 h-6 animate-spin" />
          <span v-else>Finalizar Venta</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { Search, Trash2, Check, Loader2 } from 'lucide-vue-next'
const config = useRuntimeConfig()
const toast = useToast()
const search = ref('')
const searchResults = ref([])
const cart = ref([])
const paymentMethod = ref('Efectivo')
const loading = ref(false)
const nextInvoiceId = ref('...')

const formatCurrency = (val) => {
    return new Intl.NumberFormat('es-CO', { 
        style: 'currency', 
        currency: 'COP', 
        minimumFractionDigits: 0 
    }).format(val || 0)
}

const products = ref([])

onMounted(async () => {
    // useFetch dentro de onMounted no ejecuta la petición en cliente: la lista quedaba vacía
    try {
        products.value = await $fetch(`${config.public.apiBase}/inventory/`, { credentials: 'include' }) || []
    } catch (e) {
        products.value = []
    }
})

const handleSearch = () => {
    if (search.value.length < 2) {
        searchResults.value = []
        return
    }
    searchResults.value = products.value.filter(p => 
        p.name.toLowerCase().includes(search.value.toLowerCase())
    ).slice(0, 5)
}

const addToCart = (product) => {
    const existing = cart.value.find(item => item.id === product.id)
    if (existing) {
        if (existing.qty < product.stock) existing.qty++
    } else {
        if (product.stock > 0) cart.value.push({ ...product, qty: 1 })
    }
    search.value = ''
    searchResults.value = []
}

const addToCartFromScanner = (scanned) => {
    const product = products.value.find(p => p.barcode === scanned.barcode)
    if (product) addToCart(product)
    else alert('Producto no registrado en inventario')
}

const updateQty = (item, delta) => {
    const newQty = item.qty + delta
    if (newQty > 0 && newQty <= item.stock) {
        item.qty = newQty
    }
}

const removeFromCart = (item) => {
    cart.value = cart.value.filter(i => i.id !== item.id)
}

const subtotal = computed(() => cart.value.reduce((acc, item) => acc + (item.qty * item.sale_price), 0))
const total = computed(() => subtotal.value)

const completeSale = async () => {
    loading.value = true
    try {
        const body = {
            items: cart.value.map(i => ({ product_id: i.id, quantity: i.qty })),
            payment_method: paymentMethod.value
        }
        
        const response = await $fetch(`${config.public.apiBase}/sales/`, {
            method: 'POST',
            body,
            credentials: 'include'
        })
        
        // Success: Trigger PDF download
        if (response.invoice_id) {
            window.open(`${config.public.apiBase}/sales/${response.invoice_id}/pdf`, '_blank')
            cart.value = []
            toast.success('Venta realizada con éxito')
            // Refresh local stock
            const data = await $fetch(`${config.public.apiBase}/inventory/`, { credentials: 'include' })
            products.value = data || []
        }
    } catch (e) {
        toast.error('Error al procesar la venta. Verifique stock.')
    } finally {
        loading.value = false
    }
}
</script>
