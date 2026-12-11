<template>
  <div class="space-y-6">
    <div class="flex flex-wrap justify-between items-center gap-3">
      <h1 class="text-3xl font-bold tracking-tight">Gestión de <span class="text-blue-600">Inventario</span></h1>
      <div class="flex gap-2">
        <button @click="showImport = true" class="btn-secondary flex items-center gap-2 bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 p-2 rounded-lg font-medium transition shadow-sm">
          <FileUp class="w-5 h-5" />
          Importar CSV
        </button>
        <button @click="openCreate" class="btn-primary flex items-center gap-2">
          <Plus class="w-5 h-5" />
          Registrar Producto
        </button>
      </div>
    </div>

    <!-- Search/Filters -->
    <div class="card p-4 flex gap-4 items-center">
      <div class="relative flex-grow">
        <Search class="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 w-5 h-5" />
        <input v-model="search" type="text" class="input-field !pl-10" placeholder="Buscar por nombre, código o categoría..." />
      </div>
      <select v-model="filterCategory" class="input-field max-w-[200px]">
        <option value="">Todas las categorías</option>
        <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
      </select>
    </div>

    <!-- Inventory Table -->
    <div class="card overflow-x-auto !p-0">
      <table class="w-full text-left">
        <thead class="bg-slate-50 border-bottom border-slate-100 cursor-pointer select-none">
          <tr>
            <th @click="toggleSort('barcode')" class="p-4 font-semibold text-slate-600 transition hover:bg-slate-100">
              <div class="flex items-center gap-1">
                Cód. Barras
                <ChevronUp v-if="sortBy === 'barcode' && sortOrder === 'asc'" class="w-4 h-4" />
                <ChevronDown v-if="sortBy === 'barcode' && sortOrder === 'desc'" class="w-4 h-4" />
              </div>
            </th>
            <th @click="toggleSort('name')" class="p-4 font-semibold text-slate-600 transition hover:bg-slate-100">
              <div class="flex items-center gap-1">
                Nombre
                <ChevronUp v-if="sortBy === 'name' && sortOrder === 'asc'" class="w-4 h-4" />
                <ChevronDown v-if="sortBy === 'name' && sortOrder === 'desc'" class="w-4 h-4" />
              </div>
            </th>
            <th class="p-4 font-semibold text-slate-600">Categoría</th>
            <th class="p-4 font-semibold text-slate-600">Costo / Venta</th>
            <th @click="toggleSort('stock')" class="p-4 font-semibold text-slate-600 transition hover:bg-slate-100">
              <div class="flex items-center gap-1">
                Stock
                <ChevronUp v-if="sortBy === 'stock' && sortOrder === 'asc'" class="w-4 h-4" />
                <ChevronDown v-if="sortBy === 'stock' && sortOrder === 'desc'" class="w-4 h-4" />
              </div>
            </th>
            <th class="p-4 font-semibold text-slate-600">Acciones</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="product in filteredProducts" :key="product.id" class="border-b border-slate-100 hover:bg-slate-50 transition">
            <td class="p-4 text-slate-700 font-mono text-sm">{{ product.barcode }}</td>
            <td class="p-4 font-medium text-slate-900">{{ product.name }}</td>
            <td class="p-4 text-slate-600"><span class="px-2 py-1 bg-slate-100 rounded-full text-xs font-bold uppercase">{{ product.category }}</span></td>
            <td class="p-4">
              <span class="text-xs text-slate-400 block">{{ formatCurrency(product.cost_price) }} costo</span>
              <span class="font-bold text-green-600 text-lg">{{ formatCurrency(product.sale_price) }}</span>
            </td>
            <td class="p-4">
              <span :class="['font-bold px-2 py-1 rounded-md', product.stock <= 5 ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700']">
                {{ product.stock }}
              </span>
            </td>
            <td class="p-4">
              <div class="flex gap-2">
                <button @click="editProduct(product)" class="p-2 hover:bg-blue-50 text-blue-600 rounded-lg transition"><Edit class="w-4 h-4" /></button>
                <button @click="confirmDelete(product)" class="p-2 hover:bg-red-50 text-red-600 rounded-lg transition"><Trash2 class="w-4 h-4" /></button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Modal -->
    <Teleport to="body">
      <div v-if="showModal" class="fixed inset-0 bg-slate-900/50 backdrop-blur-sm flex items-center justify-center p-4 z-[100]">
        <div class="bg-white rounded-2xl shadow-2xl w-full max-w-lg p-8 border border-slate-200">
          <div class="flex justify-between items-center mb-6">
            <h2 class="text-2xl font-bold">{{ editingProduct ? 'Editar' : 'Nuevo' }} Producto</h2>
            <button @click="showModal = false" class="p-2 hover:bg-slate-100 rounded-full transition"><X class="w-6 h-6" /></button>
          </div>

          <form @submit.prevent="saveProduct" class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-slate-700 mb-1">Código de Barras</label>
              <BarcodeScanner v-model="form.barcode" :show-search="!editingProduct" @found="onBarcodeFound" />
            </div>

            <div class="grid grid-cols-2 gap-4">
              <div class="col-span-2">
                <label class="block text-sm font-medium text-slate-700 mb-1">Nombre</label>
                <input v-model="form.name" type="text" class="input-field" placeholder="Nombre completo" required />
              </div>
              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">Precio Compra ($)</label>
                <input v-model.number="form.cost_price" type="number" step="0.01" class="input-field" required />
              </div>
              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">Precio Venta ($)</label>
                <input v-model.number="form.sale_price" type="number" step="0.01" class="input-field" required />
              </div>
              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">Stock Inicial</label>
                <input v-model.number="form.stock" type="number" class="input-field" required />
              </div>
              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">Categoría</label>
                <input v-model="form.category" type="text" class="input-field" placeholder="Ej: Bebidas" list="cat-suggestions" required />
                <datalist id="cat-suggestions">
                    <option v-for="cat in categories" :key="cat" :value="cat" />
                </datalist>
              </div>
            </div>

            <button type="submit" :disabled="saving" class="btn-primary w-full mt-4 flex justify-center items-center gap-2">
              <Loader2 v-if="saving" class="w-5 h-5 animate-spin" />
              {{ editingProduct ? 'Actualizar' : 'Guardar' }} Producto
            </button>
          </form>
        </div>
      </div>
    </Teleport>

    <!-- Import Modal -->
    <Teleport to="body">
        <div v-if="showImport" class="fixed inset-0 bg-slate-900/50 backdrop-blur-sm flex items-center justify-center p-4 z-[100]">
            <div class="bg-white rounded-2xl p-8 max-w-md w-full">
                <h2 class="text-xl font-bold mb-4">Importar CSV</h2>
                <input type="file" @change="handleFileUpload" class="mb-4" accept=".csv" />
                <button @click="uploadFile" class="btn-primary w-full">Subir Archivo</button>
                <button @click="showImport = false" class="mt-2 text-sm text-slate-500 w-full">Cancelar</button>
            </div>
        </div>
    </Teleport>
  </div>
</template>

<script setup>
import { Plus, Search, FileUp, Edit, Trash2, X, Loader2, ChevronUp, ChevronDown } from 'lucide-vue-next'
const config = useRuntimeConfig()
const toast = useToast()

const search = ref('')
const filterCategory = ref('')
const products = ref([])
const showModal = ref(false)
const showImport = ref(false)
const saving = ref(false)
const editingProduct = ref(null)
const selectedFile = ref(null)

const sortBy = ref('name')
const sortOrder = ref('asc')

const formatCurrency = (val) => {
    return new Intl.NumberFormat('es-CO', { 
        style: 'currency', 
        currency: 'COP', 
        minimumFractionDigits: 0 
    }).format(val || 0)
}

const form = reactive({
  barcode: '',
  name: '',
  cost_price: 0,
  sale_price: 0,
  stock: 0,
  category: ''
})

const fetchProducts = async () => {
  const data = await $fetch('/api/inventory/', { credentials: 'include' })
  products.value = data || []
}

onMounted(fetchProducts)

const categories = computed(() => [...new Set(products.value.map(p => p.category))])

const filteredProducts = computed(() => {
  const result = products.value.filter(p => {
    const searchLower = search.value.toLowerCase()
    const matchesSearch = p.name.toLowerCase().includes(searchLower) || 
                          p.barcode.includes(search.value) ||
                          p.category.toLowerCase().includes(searchLower)
    const matchesCat = !filterCategory.value || p.category === filterCategory.value
    return matchesSearch && matchesCat
  })

  return result.sort((a, b) => {
    const modifier = sortOrder.value === 'asc' ? 1 : -1
    if (a[sortBy.value] < b[sortBy.value]) return -1 * modifier
    if (a[sortBy.value] > b[sortBy.value]) return 1 * modifier
    return 0
  })
})

const toggleSort = (field) => {
  if (sortBy.value === field) {
    sortOrder.value = sortOrder.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortBy.value = field
    sortOrder.value = 'asc'
  }
}

const openCreate = () => {
    editingProduct.value = null
    Object.assign(form, { barcode: '', name: '', cost_price: 0, sale_price: 0, stock: 0, category: '' })
    showModal.value = true
}

const onBarcodeFound = (data) => {
    form.barcode = data.barcode
    form.name = data.name + (data.brand ? ` (${data.brand})` : '')
    form.category = data.category
    
    if (data.exists_locally) {
        form.cost_price = data.cost_price
        form.sale_price = data.sale_price
        form.stock = data.stock
    }
}

const saveProduct = async () => {
    saving.value = true
    const url = editingProduct.value ? `/api/inventory/${editingProduct.value.id}` : `/api/inventory/`
    const method = editingProduct.value ? 'PUT' : 'POST'
    
    try {
        await $fetch(url, {
            method,
            body: form,
            credentials: 'include'
        })
        toast.success(`Producto ${editingProduct.value ? 'actualizado' : 'creado'} correctamente`)
        showModal.value = false
        await fetchProducts()
    } catch (e) {
        toast.error('Error al guardar producto')
    } finally {
        saving.value = false
    }
}

const editProduct = (product) => {
    editingProduct.value = product
    Object.assign(form, product)
    showModal.value = true
}

const confirmDelete = async (product) => {
    if (confirm(`¿Eliminar ${product.name}?`)) {
        await $fetch(`/api/inventory/${product.id}`, { method: 'DELETE', credentials: 'include' })
        await fetchProducts()
    }
}

const handleFileUpload = (event) => {
    selectedFile.value = event.target.files[0]
}

const uploadFile = async () => {
    if (!selectedFile.value) {
        toast.error('Selecciona un archivo primero')
        return
    }
    
    const formData = new FormData()
    formData.append('file', selectedFile.value)
    
    try {
        await $fetch('/api/inventory/import', {
            method: 'POST',
            body: formData,
            credentials: 'include'
        })
        toast.success('Inventario importado con éxito')
        showImport.value = false
        selectedFile.value = null
        await fetchProducts()
    } catch (e) {
        toast.error('Error al importar el archivo. Verifica el formato.')
    }
}
</script>
