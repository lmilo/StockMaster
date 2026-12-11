export default defineNuxtPlugin(async () => {
  const { fetchUser } = useAuth()

  // Corre en servidor y cliente: el servidor reenvía la cookie y pinta el layout correcto,
  // así no hay desajuste de hidratación entre landing y sidebar.
  await fetchUser()
})
