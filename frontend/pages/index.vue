<template>
  <div class="max-w-4xl mx-auto py-12 px-4">
    <!-- Hero Section -->
    <div class="text-center mb-16">
      <div class="inline-block p-3 bg-blue-100 rounded-2xl mb-6">
        <Package class="w-12 h-12 text-blue-600" />
      </div>
      <h1 class="text-5xl font-extrabold text-slate-900 mb-4 tracking-tight">
        Controla tu Inventario como un <span class="text-blue-600">Profesional</span>
      </h1>
      <p class="text-xl text-slate-600 max-w-2xl mx-auto">
        La plataforma SaaS definitiva para la gestión de stock y facturación administrativa. Diseñada para tiendas modernas.
      </p>
    </div>

    <div class="grid md:grid-cols-2 gap-12 items-center">
      <!-- Left: Features -->
      <div class="space-y-8">
        <div class="flex gap-4">
          <div class="bg-white p-3 rounded-lg shadow-md border border-slate-100 h-fit">
            <Zap class="w-6 h-6 text-yellow-500" />
          </div>
          <div>
            <h3 class="font-bold text-lg">Escaneo Inteligente</h3>
            <p class="text-slate-500">Integración con Open Food Facts para autocompletar productos mediante códigos de barras.</p>
          </div>
        </div>
        <div class="flex gap-4">
          <div class="bg-white p-3 rounded-lg shadow-md border border-slate-100 h-fit">
            <BarChart3 class="w-6 h-6 text-green-500" />
          </div>
          <div>
            <h3 class="font-bold text-lg">Análisis de Pareto</h3>
            <p class="text-slate-500">Identifica el 20% de productos que generan el 80% de tus ingresos automáticamente.</p>
          </div>
        </div>
        <div class="flex gap-4">
          <div class="bg-white p-3 rounded-lg shadow-md border border-slate-100 h-fit">
            <ShieldCheck class="w-6 h-6 text-blue-500" />
          </div>
          <div>
            <h3 class="font-bold text-lg">Seguridad SaaS</h3>
            <p class="text-slate-500">Aislamiento total de datos entre tiendas con autenticación JWT segura.</p>
          </div>
        </div>
      </div>

      <!-- Right: Auth Form -->
      <div class="card bg-white p-8 border-t-4 border-blue-600 shadow-2xl">
        <div v-if="!isForgotPassword" class="flex mb-8 bg-slate-100 p-1 rounded-lg">
          <button 
            @click="isLogin = true" 
            :class="['flex-1 py-2 text-sm font-bold rounded-md transition-all', isLogin ? 'bg-white shadow text-blue-600' : 'text-slate-500 hover:text-slate-700']"
          >
            Iniciar Sesión
          </button>
          <button 
            @click="isLogin = false" 
            :class="['flex-1 py-2 text-sm font-bold rounded-md transition-all', !isLogin ? 'bg-white shadow text-blue-600' : 'text-slate-500 hover:text-slate-700']"
          >
            Registrarse
          </button>
        </div>

        <form v-if="!isForgotPassword" @submit.prevent="handleSubmit" class="space-y-4">
          <div v-if="!isLogin">
            <label class="block text-sm font-medium text-slate-700 mb-1">Nombre de la Tienda</label>
            <input v-model="form.store_name" type="text" class="input-field" placeholder="Mi Supertienda" required />
          </div>
          
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">Correo Electrónico</label>
            <input v-model="form.email" type="email" class="input-field" placeholder="email@ejemplo.com" required />
          </div>

          <div>
            <div class="flex justify-between items-center mb-1">
              <label class="block text-sm font-medium text-slate-700">Contraseña</label>
              <button v-if="isLogin" type="button" @click="isForgotPassword = true" class="text-xs text-blue-600 font-medium hover:underline">¿Olvidaste tu contraseña?</button>
            </div>
            <div class="relative">
              <input v-model="form.password" :type="showPass ? 'text' : 'password'" class="input-field pr-10" placeholder="••••••••" required />
              <button @click.prevent="showPass = !showPass" class="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400">
                <Eye v-if="showPass" class="w-5 h-5" />
                <EyeOff v-else class="w-5 h-5" />
              </button>
            </div>
          </div>

          <button type="submit" :disabled="loading" class="btn-primary w-full mt-4 flex justify-center items-center gap-2">
            <Loader2 v-if="loading" class="w-5 h-5 animate-spin" />
            {{ isLogin ? 'Entrar' : 'Empezar ahora' }}
          </button>
        </form>

        <form v-else @submit.prevent="handleForgotPassword" class="space-y-4">
          <div v-if="forgotStep === 1">
            <h3 class="font-bold text-lg mb-2">Recuperar Contraseña</h3>
            <p class="text-sm text-slate-500 mb-4">Ingresa tu correo asociado y te enviaremos un código de validación.</p>
            <label class="block text-sm font-medium text-slate-700 mb-1">Correo Electrónico</label>
            <input v-model="forgotForm.email" type="email" class="input-field" placeholder="email@ejemplo.com" required />
            
            <button type="submit" :disabled="loading" class="btn-primary w-full mt-4 flex justify-center items-center gap-2">
              <Loader2 v-if="loading" class="w-5 h-5 animate-spin" />
              Enviar Código
            </button>
            <button type="button" @click="isForgotPassword = false" class="w-full text-center text-sm font-bold text-slate-500 mt-4 hover:text-slate-700">Volver a Iniciar Sesión</button>
          </div>

          <div v-else-if="forgotStep === 2">
            <h3 class="font-bold text-lg mb-2">Código de Verificación</h3>
            <p class="text-sm text-slate-500 mb-4">Ingresa el código OTP de 6 dígitos que enviamos a tu correo.</p>
            
            <label class="block text-sm font-medium text-slate-700 mb-1">Código OTP</label>
            <input v-model="forgotForm.token" type="text" class="input-field tracking-widest text-center font-bold text-lg mb-3" maxlength="6" required />
            
            <button type="submit" :disabled="loading" class="btn-primary w-full flex justify-center items-center gap-2">
              <Loader2 v-if="loading" class="w-5 h-5 animate-spin" />
              Verificar Código
            </button>
            <button type="button" @click="forgotStep = 1" class="w-full text-center text-sm font-bold text-slate-500 mt-4 hover:text-slate-700">Volver Atrás</button>
          </div>

          <div v-else>
            <h3 class="font-bold text-lg mb-2">Nueva Contraseña</h3>
            <p class="text-sm text-slate-500 mb-4">Tu identidad ha sido verificada. Ingresa tu nueva contraseña para continuar.</p>
            
            <label class="block text-sm font-medium text-slate-700 mb-1">Nueva Contraseña</label>
            <input v-model="forgotForm.new_password" type="password" class="input-field mb-4" required />
            
            <button type="submit" :disabled="loading" class="btn-primary w-full flex justify-center items-center gap-2">
              <Loader2 v-if="loading" class="w-5 h-5 animate-spin" />
              Establecer Nueva Contraseña
            </button>
            <button type="button" @click="forgotStep = 2" class="w-full text-center text-sm font-bold text-slate-500 mt-4 hover:text-slate-700">Volver Atrás</button>
          </div>
        </form>

        <p v-if="error" class="mt-4 text-sm text-red-500 text-center font-medium">{{ error }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { Package, Zap, BarChart3, ShieldCheck, Eye, EyeOff, Loader2 } from 'lucide-vue-next'
const { user, login, register } = useAuth()

// Redirect if already logged in
watchEffect(() => {
  if (user.value) {
    navigateTo('/dashboard')
  }
})

const isLogin = ref(true)
const showPass = ref(false)
const loading = ref(false)
const error = ref('')

const isForgotPassword = ref(false)
const forgotStep = ref(1)

const form = reactive({
  store_name: '',
  email: '',
  password: ''
})

const forgotForm = reactive({ email: '', token: '', new_password: '' })

const toast = useToast()
const config = useRuntimeConfig()

const handleSubmit = async () => {
  loading.value = true
  error.value = ''
  
  try {
    let success = false
    if (isLogin.value) {
      success = await login(form.email, form.password)
      if (success) {
        toast.success(`¡Bienvenido de nuevo!`)
        navigateTo('/dashboard')
      }
      else error.value = 'Correo o contraseña incorrectos'
    } else {
      success = await register(form.store_name, form.email, form.password)
      if (success) {
        toast.success('Registro exitoso. Ahora puedes iniciar sesión.')
        isLogin.value = true
        error.value = ''
      } else {
        // Intentar obtener el mensaje de error específico del backend
        const msg = typeof success === 'string' ? success : 'Error al registrar. Inténtalo de nuevo.'
        error.value = msg
        toast.error(msg)
      }
    }
  } catch (e) {
    error.value = 'Ocurrió un problema inesperado.'
  } finally {
    loading.value = false
  }
}

const handleForgotPassword = async () => {
  loading.value = true
  error.value = ''
  try {
    if (forgotStep.value === 1) {
      await $fetch(`${config.public.apiBase}/auth/forgot-password`, {
        method: 'POST',
        body: { email: forgotForm.email }
      })
      toast.success('Si el correo existe, hemos enviado un código OTP.')
      forgotStep.value = 2
    } else if (forgotStep.value === 2) {
      await $fetch(`${config.public.apiBase}/auth/verify-otp`, {
        method: 'POST',
        body: { 
          email: forgotForm.email, 
          token: forgotForm.token
        }
      })
      toast.success('Código verificado con éxito.')
      forgotStep.value = 3
    } else {
      await $fetch(`${config.public.apiBase}/auth/reset-password`, {
        method: 'POST',
        body: { 
          email: forgotForm.email, 
          token: forgotForm.token, 
          new_password: forgotForm.new_password 
        }
      })
      toast.success('Contraseña actualizada correctamente.')
      isForgotPassword.value = false
      forgotStep.value = 1
      isLogin.value = true
      form.email = forgotForm.email
    }
  } catch (e) {
    const detail = e.response?._data?.detail
    error.value = typeof detail === 'string' ? detail : 'Ha ocurrido un error al procesar la solicitud.'
    toast.error(error.value)
  } finally {
    loading.value = false
  }
}
</script>
