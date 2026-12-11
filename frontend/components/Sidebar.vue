<template>
  <div v-if="menuOpen" class="fixed inset-0 bg-slate-900/50 z-[45] lg:hidden" @click="menuOpen = false" aria-hidden="true"></div>
  <aside
    id="sidebar"
    class="w-64 bg-slate-900 text-white min-h-screen flex flex-col fixed left-0 top-0 z-[50] transition-transform duration-200 lg:translate-x-0"
    :class="menuOpen ? 'translate-x-0' : '-translate-x-full'"
  >
    <div class="p-6 border-b border-slate-800">
      <div class="flex items-center gap-3">
        <div class="p-2 bg-blue-600 rounded-lg">
          <Box class="w-6 h-6 text-white" />
        </div>
        <div>
          <h1 class="font-bold text-lg leading-tight italic">StockMaster <span class="text-blue-400 font-black">Pro</span></h1>
          <p class="text-[10px] text-slate-400 uppercase tracking-widest font-bold">Gestión PRO</p>
        </div>
      </div>
    </div>

    <nav class="flex-grow p-4 mt-4 space-y-1">
      <NuxtLink 
        v-for="item in navItems" 
        :key="item.path"
        :to="item.path"
        class="flex items-center gap-3 p-3 rounded-xl transition-all font-medium hover:bg-slate-800 group"
        :class="{ 'bg-blue-600/10 text-blue-400 border border-blue-600/20': $route.path === item.path, 'text-slate-400': $route.path !== item.path }"
      >
        <component :is="item.icon" class="w-5 h-5 group-hover:scale-110 transition" />
        {{ item.name }}
      </NuxtLink>
    </nav>

    <div class="p-4 border-t border-slate-800 space-y-2">
      <div @dblclick="isProfileOpen = true" class="px-3 py-2 bg-slate-800/50 rounded-xl border border-slate-800 cursor-pointer hover:bg-slate-700/50 transition" title="Doble clic para editar perfil">
         <p class="text-xs text-slate-500 mb-1 leading-none uppercase font-bold tracking-tighter">Usuario activo</p>
         <p class="text-sm font-semibold truncate">{{ user?.store_name || 'Admin' }}</p>
      </div>
      <button 
        @click="logout" 
        class="flex items-center gap-3 p-3 w-full rounded-xl text-red-400 hover:bg-red-400/5 transition font-medium"
      >
        <LogOut class="w-5 h-5" />
        Cerrar Sesión
      </button>
    </div>
  </aside>
  <ProfileModal :isOpen="isProfileOpen" @close="isProfileOpen = false" />
</template>

<script setup>
import { ref } from 'vue'
import { LayoutDashboard, Package, ShoppingCart, FileText, LogOut, Box } from 'lucide-vue-next'
import ProfileModal from './ProfileModal.vue'

const isProfileOpen = ref(false)
const menuOpen = useState('menuOpen', () => false)
const route = useRoute()
// El cajón se cierra al navegar
watch(() => route.path, () => { menuOpen.value = false })
const { user, logout } = useAuth()

const navItems = [
  { name: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
  { name: 'Inventario', path: '/inventario', icon: Package },
  { name: 'Ventas', path: '/ventas', icon: ShoppingCart },
  { name: 'Facturas', path: '/facturas', icon: FileText }
]
</script>
