import { createApp } from 'vue'
import App from './App.vue'
import './assets/main.css'
import router from './router'
import pinia from './stores'
import { useAuthStore } from './stores/authStore'

const app = createApp(App)

app.use(pinia)

// Initialize auth store and restore session
const authStore = useAuthStore()

// Restore session from localStorage
authStore.restoreSession().then((restored) => {
  if (restored) {
    console.log('[Auth] Session restored successfully')
  } else {
    console.log('[Auth] No session to restore')
  }
})

// Multi-tab synchronization using BroadcastChannel
if (typeof BroadcastChannel !== 'undefined') {
  const bc = new BroadcastChannel('auth')
  bc.onmessage = (event) => {
    if (event.data.type === 'logout') {
      // Another tab logged out, sync local state
      authStore.clearAuthData()
      router.push('/login')
    } else if (event.data.type === 'token_refreshed') {
      // Another tab refreshed tokens, sync local state
      if (event.data.accessToken) authStore.accessToken = event.data.accessToken
      if (event.data.refreshToken) authStore.refreshToken = event.data.refreshToken
    }
  }
}

app.use(router)
app.mount('#app')
