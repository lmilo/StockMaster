// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  devtools: { enabled: true },
  css: ['~/assets/css/main.css'],
  modules: [
    '@nuxtjs/tailwindcss',
    '@vite-pwa/nuxt',
    '@pinia/nuxt'
  ],
  pwa: {
    manifest: {
      name: 'StockMaster Pro',
      short_name: 'StockMaster',
      description: 'SaaS Inventory and Billing System',
      theme_color: '#0f172a',
      icons: [
        {
          src: 'pwa-192x192.png',
          sizes: '192x192',
          type: 'image/png'
        },
        {
          src: 'pwa-512x512.png',
          sizes: '512x512',
          type: 'image/png'
        }
      ]
    },
    workbox: {
      navigateFallback: '/',
    },
    devOptions: {
      enabled: true,
      type: 'module'
    }
  },
  routeRules: {
    '/api/**': { proxy: (process.env.NUXT_BACKEND_URL || 'http://localhost:8000') + '/api/**' }
  },
  runtimeConfig: {
    public: {
      apiBase: '/api'
    }
  }
})
