<template>
  <Teleport to="body">
    <div v-if="isOpen" class="fixed inset-0 bg-slate-900/50 backdrop-blur-sm flex items-center justify-center p-4 z-[200]">
      <div class="bg-white rounded-2xl shadow-xl w-full max-w-md p-6 border border-slate-200">
        <div class="flex justify-between items-center mb-6">
          <h2 class="text-2xl font-bold">Perfil de Usuario</h2>
          <button @click="close" class="p-2 hover:bg-slate-100 rounded-full transition"><X class="w-6 h-6" /></button>
        </div>

        <div class="space-y-6">
          <!-- Store Name Editing -->
          <div>
            <label class="block text-sm font-medium text-slate-700 mb-1">Nombre de la Tienda</label>
            <div class="flex gap-2">
              <input v-model="form.store_name" type="text" class="input-field" placeholder="Mi Supertienda" />
              <button @click="updateProfile" :disabled="savingProfile" class="btn-primary w-24 flex justify-center items-center">
                <Loader2 v-if="savingProfile" class="w-4 h-4 animate-spin" />
                <span v-else>Guardar</span>
              </button>
            </div>
          </div>
          
          <hr class="border-slate-100" />

          <!-- Password Reset Area -->
          <div>
            <h3 class="font-bold text-slate-900 mb-2">Cambiar Contraseña</h3>
            
            <div v-if="step === 0">
              <p class="text-sm text-slate-500 mb-4">Te enviaremos un código de validación a <strong>{{ user?.email }}</strong> para confirmar tu identidad.</p>
              <button @click="requestOTP" :disabled="requestingOTP" class="btn-secondary w-full border border-slate-300 bg-white text-slate-700 hover:bg-slate-50 transition p-2 rounded-lg flex justify-center items-center gap-2">
                <Loader2 v-if="requestingOTP" class="w-4 h-4 animate-spin" />
                <span class="font-medium">Enviar Código OTP</span>
              </button>
            </div>
            
            <div v-else-if="step === 1" class="space-y-4">
              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">Código OTP (6 dígitos)</label>
                <input v-model="pwdForm.token" type="text" class="input-field tracking-widest text-center font-bold text-lg" maxlength="6" required />
              </div>
              <button @click="verifyOTP" :disabled="verifyingOTP" class="btn-primary w-full flex justify-center items-center gap-2">
                <Loader2 v-if="verifyingOTP" class="w-4 h-4 animate-spin" />
                Verificar Código
              </button>
              <button @click="step = 0" class="w-full text-sm font-medium text-slate-500 mt-2 hover:text-slate-700">Volver Atrás</button>
            </div>

            <form v-else @submit.prevent="submitPasswordChange" class="space-y-4">
              <p class="text-sm text-slate-500 mb-2">Código verificado. Ingresa tu nueva contraseña.</p>
              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">Nueva Contraseña</label>
                <input v-model="pwdForm.new_password" type="password" class="input-field" required />
              </div>
              <button type="submit" :disabled="changingPwd" class="btn-primary w-full flex justify-center items-center gap-2">
                <Loader2 v-if="changingPwd" class="w-4 h-4 animate-spin" />
                Actualizar Contraseña
              </button>
              <button type="button" @click="step = 1" class="w-full text-sm font-medium text-slate-500 mt-2 hover:text-slate-700">Volver Atrás</button>
            </form>
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { X, Loader2 } from 'lucide-vue-next'
const props = defineProps({ isOpen: Boolean })
const emit = defineEmits(['close'])

const { user, logout } = useAuth()
const config = useRuntimeConfig()
const toast = useToast()

const form = reactive({ store_name: '' })
const pwdForm = reactive({ token: '', new_password: '' })

const savingProfile = ref(false)
const requestingOTP = ref(false)
const verifyingOTP = ref(false)
const changingPwd = ref(false)
const step = ref(0)

watch(() => props.isOpen, (val) => {
  if (val && user.value) {
    form.store_name = user.value.store_name || ''
    step.value = 0
    pwdForm.token = ''
    pwdForm.new_password = ''
  }
})

const close = () => emit('close')

const updateProfile = async () => {
    savingProfile.value = true
    try {
        const res = await $fetch(`${config.public.apiBase}/auth/me`, {
            method: 'PUT',
            body: { store_name: form.store_name },
            credentials: 'include'
        })
        user.value.store_name = res.store_name
        toast.success('Perfil actualizado correctamente')
    } catch (e) {
        toast.error('Error al actualizar el perfil')
    } finally {
        savingProfile.value = false
    }
}

const requestOTP = async () => {
    requestingOTP.value = true
    try {
        await $fetch(`${config.public.apiBase}/auth/forgot-password`, {
            method: 'POST',
            body: { email: user.value.email }
        })
        toast.success('Código enviado a tu correo')
        step.value = 1
    } catch (e) {
        toast.error('Error al solicitar el código')
    } finally {
        requestingOTP.value = false
    }
}

const verifyOTP = async () => {
    verifyingOTP.value = true
    try {
        await $fetch(`${config.public.apiBase}/auth/verify-otp`, {
            method: 'POST',
            body: { email: user.value.email, token: pwdForm.token }
        })
        toast.success('Código verificado')
        step.value = 2
    } catch (e) {
        toast.error('Código inválido o expirado')
    } finally {
        verifyingOTP.value = false
    }
}

const submitPasswordChange = async () => {
    changingPwd.value = true
    try {
        await $fetch(`${config.public.apiBase}/auth/reset-password`, {
            method: 'POST',
            body: { email: user.value.email, token: pwdForm.token, new_password: pwdForm.new_password }
        })
        toast.success('Contraseña actualizada. Inicia sesión nuevamente.')
        close()
        logout()
    } catch (e) {
        toast.error(e.response?._data?.detail || 'Error al actualizar contraseña')
    } finally {
        changingPwd.value = false
    }
}
</script>
