export const useAuth = () => {
  const user = useState('user', () => null)
  const config = useRuntimeConfig()

  const fetchUser = async () => {
    try {
      const { data, error } = await useFetch(`${config.public.apiBase}/auth/me`, {
        credentials: 'include',
        // En SSR el navegador no interviene: sin reenviar la cookie el servidor pinta la landing
        headers: useRequestHeaders(['cookie']),
        key: 'auth-me',
      })
      if (!error.value && data.value) {
        user.value = data.value
        return true
      }
      user.value = null
      return false
    } catch (e) {
      user.value = null
      return false
    }
  }

  const login = async (email, password) => {
    try {
      const { data, error } = await useFetch(`${config.public.apiBase}/auth/login`, {
        method: 'POST',
        body: { email, password },
        watch: false,
        credentials: 'include'
      })
      if (error.value) throw error.value
      
      // After login, fetch the real user info from the session
      await fetchUser()
      if (user.value) {
        navigateTo('/dashboard')
        return true
      }
      return false
    } catch (e) {
      console.error('Login failed', e)
      return false
    }
  }

  const register = async (store_name, email, password) => {
    try {
      const { data, error } = await useFetch(`${config.public.apiBase}/auth/register`, {
        method: 'POST',
        body: { store_name, email, password },
        watch: false,
        credentials: 'include'
      })
      if (error.value) throw error.value
      return true
    } catch (e) {
      console.error('Registration failed', e)
      return false
    }
  }

  const logout = async () => {
    await useFetch(`${config.public.apiBase}/auth/logout`, { method: 'POST', credentials: 'include' })
    user.value = null
    navigateTo('/')
  }

  return {
    user,
    fetchUser,
    login,
    register,
    logout
  }
}
