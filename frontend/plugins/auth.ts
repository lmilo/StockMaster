export default defineNuxtPlugin(async (nuxtApp) => {
  const { fetchUser } = useAuth()
  
  // Fetch user info on application mount to restore session
  if (process.client) {
    await fetchUser()
  }
})
