<template>
  <div class="min-h-screen bg-slate-50 font-sans text-slate-900 antialiased transition-all duration-300 flex flex-col">
    <!-- Landing Navbar (Only for unauthenticated or landing) -->
    <header v-if="showLandingUI" class="sticky top-0 z-40 w-full border-b border-slate-200 bg-white/80 backdrop-blur-md">
      <div class="container mx-auto flex h-14 items-center justify-between px-4 sm:px-6 lg:px-8">
        <div class="flex items-center gap-2">
          <div class="p-1.5 bg-blue-600 rounded-lg">
            <Box class="w-6 h-6 text-white" />
          </div>
          <span class="text-xl font-black italic tracking-tight">StockMaster <span class="text-blue-600">Pro</span></span>
        </div>
      </div>
    </header>

    <!-- Sidebar (Only for authenticated users in dashboard) -->
    <Sidebar v-if="showSidebar" />

    <!-- Barra superior móvil: el sidebar es un cajón por debajo de lg -->
    <div v-if="showSidebar" class="lg:hidden fixed top-0 inset-x-0 z-40 h-14 bg-slate-900 text-white flex items-center gap-3 px-4">
      <button
        type="button"
        class="p-2 -ml-2 rounded-lg hover:bg-slate-800"
        aria-label="Abrir menú"
        aria-controls="sidebar"
        :aria-expanded="menuOpen"
        @click="menuOpen = true"
      >
        <Menu class="w-6 h-6" />
      </button>
      <span class="font-bold italic">StockMaster <span class="text-blue-400 font-black">Pro</span></span>
    </div>

    <!-- Main Content -->
    <main :class="{ 'container mx-auto py-8 px-4 sm:px-6 lg:px-8': showLandingUI, 'px-4 sm:px-8 pb-8 pt-20 lg:pt-8 lg:pl-64 flex-grow': showSidebar }">
      <slot />
    </main>

    <!-- Global Components -->
    <ToastContainer />

    <!-- Footer (Only for landing/auth) -->
    <footer v-if="showLandingUI" class="bg-white border-t border-slate-200 p-6 text-center text-slate-500 text-sm mt-auto">
      <p>&copy; 2026 StockMaster Pro SaaS. Todos los derechos reservados.</p>
    </footer>
  </div>
</template>

<script setup>
import { Box, Menu } from 'lucide-vue-next'
const menuOpen = useState('menuOpen', () => false)
const { user } = useAuth()
const route = useRoute()

// Computed to hide sidebar on login/landing even if user state is temporarily present
const isAuthPage = computed(() => route.path === '/' || route.path === '/login')
const showSidebar = computed(() => user.value && !isAuthPage.value)
const showLandingUI = computed(() => !user.value || isAuthPage.value)
</script>
