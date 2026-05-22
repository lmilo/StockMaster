<template>
  <div class="relative">
    <div class="flex gap-2">
      <input 
        v-model="barcode" 
        type="text" 
        class="input-field font-mono" 
        placeholder="Escanear o digitar código..." 
        @keyup.enter="handleLookup"
      />
      <button v-if="showSearch" @click="handleLookup" :disabled="loading" class="p-2 bg-slate-900 text-white rounded-lg hover:bg-slate-800 transition disabled:opacity-50">
        <Search v-if="!loading" class="w-5 h-5" />
        <Loader2 v-else class="w-5 h-5 animate-spin" />
      </button>
    </div>
    
    <p v-if="error" class="text-xs text-red-500 mt-1 font-medium">{{ error }}</p>
    <p v-if="success" class="text-xs text-green-600 mt-1 font-medium">Producto encontrado!</p>
  </div>
</template>

<script setup>
import { Search, Loader2 } from 'lucide-vue-next'
const props = defineProps({
  showSearch: { type: Boolean, default: true }
})
const emit = defineEmits(['found', 'error'])
const config = useRuntimeConfig()

const barcode = defineModel()
const loading = ref(false)
const error = ref('')
const success = ref(false)

const handleLookup = async () => {
  if (!barcode.value) return
  
  loading.value = true
  error.value = ''
  success.value = false
  
  try {
    const data = await $fetch(`/api/inventory/lookup/${barcode.value}`, {
      credentials: 'include'
    })
    if (data && data.name) {
      emit('found', { ...data, barcode: barcode.value })
      success.value = true
    } else {
      error.value = 'No se encontró información del producto.'
      emit('error', 'Not found')
    }
  } catch (e) {
    error.value = 'Error al consultar el código.'
    emit('error', e)
  } finally {
    loading.value = false
  }
}
</script>
