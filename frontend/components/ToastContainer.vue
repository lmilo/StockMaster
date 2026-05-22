<template>
  <div class="fixed bottom-4 right-4 z-[200] space-y-2 pointer-events-none">
    <TransitionGroup 
      enter-active-class="transform ease-out duration-300 transition"
      enter-from-class="translate-y-2 opacity-0 sm:translate-y-0 sm:translate-x-2"
      enter-to-class="translate-y-0 opacity-100 sm:translate-x-0"
      leave-active-class="transition ease-in duration-100"
      leave-from-class="opacity-100"
      leave-to-class="opacity-0"
    >
      <div 
        v-for="toast in toasts" 
        :key="toast.id"
        class="pointer-events-auto w-full max-w-sm bg-white rounded-lg shadow-lg border-l-4 p-4 flex items-center gap-3 transition-all"
        :class="{
          'border-green-500': toast.type === 'success',
          'border-red-500': toast.type === 'error',
          'border-blue-500': toast.type === 'info'
        }"
      >
        <div class="flex-shrink-0">
          <CheckCircle2 v-if="toast.type === 'success'" class="w-5 h-5 text-green-500" />
          <XCircle v-else-if="toast.type === 'error'" class="w-5 h-5 text-red-500" />
          <Info v-else class="w-5 h-5 text-blue-500" />
        </div>
        <p class="text-sm font-medium text-slate-800">{{ toast.message }}</p>
        <button 
          @click="remove(toast.id)"
          class="ml-auto flex-shrink-0 text-slate-400 hover:text-slate-600 transition"
        >
          <X class="w-4 h-4" />
        </button>
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup>
import { CheckCircle2, XCircle, Info, X } from 'lucide-vue-next'
const { toasts, remove } = useToast()
</script>
