/**
 * Authentication store for managing user session and tokens
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/services/authApi'
import type { User, QuotaInfo, LoginResponse } from '@/types/auth'

export const useAuthStore = defineStore('auth', () => {
  // State
  const user = ref<User | null>(null)
  const accessToken = ref<string | null>(null)
  const refreshToken = ref<string | null>(null)
  const quota = ref<QuotaInfo | null>(null)

  // Computed
  const isAuthenticated = computed(() => !!user.value && !!accessToken.value)

  // Actions
  const setAuthData = (loginResponse: LoginResponse) => {
    user.value = loginResponse.user
    accessToken.value = loginResponse.access_token
    refreshToken.value = loginResponse.refresh_token
    quota.value = loginResponse.quota

    // Persist tokens
    localStorage.setItem('access_token', loginResponse.access_token)
    localStorage.setItem('refresh_token', loginResponse.refresh_token)
    localStorage.setItem('user', JSON.stringify(loginResponse.user))
  }

  const clearAuthData = () => {
    user.value = null
    accessToken.value = null
    refreshToken.value = null
    quota.value = null

    // Clear persisted tokens
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('user')
    localStorage.removeItem('quota')
  }

  const sendOTP = async (type: 'phone' | 'email', identifier: string) => {
    try {
      const response = await authApi.sendOTP(type, identifier)
      return { success: true, data: response }
    } catch (error: any) {
      const message = error.response?.data?.error?.message || '发送验证码失败'
      return { success: false, error: message }
    }
  }

  const verifyOTP = async (type: 'phone' | 'email', identifier: string, code: string) => {
    try {
      const response = await authApi.verifyOTP(type, identifier, code)
      setAuthData(response)
      return { success: true, data: response }
    } catch (error: any) {
      const message = error.response?.data?.error?.message || '验证码错误'
      return { success: false, error: message }
    }
  }

  const passwordLogin = async (identifier: string, password: string) => {
    try {
      const response = await authApi.passwordLogin(identifier, password)
      setAuthData(response)
      return { success: true, data: response }
    } catch (error: any) {
      const message = error.response?.data?.error?.message || '登录失败'
      return { success: false, error: message }
    }
  }

  const refreshAccessToken = async () => {
    try {
      if (!refreshToken.value) {
        throw new Error('No refresh token available')
      }

      const response = await authApi.refreshToken(refreshToken.value)
      accessToken.value = response.access_token
      refreshToken.value = response.refresh_token

      localStorage.setItem('access_token', response.access_token)
      localStorage.setItem('refresh_token', response.refresh_token)

      return { success: true }
    } catch (error: any) {
      clearAuthData()
      return { success: false, error: 'Token refresh failed' }
    }
  }

  const fetchCurrentUser = async () => {
    try {
      const response = await authApi.getCurrentUser()
      user.value = response.user
      quota.value = response.quota
      return { success: true, data: response }
    } catch (error: any) {
      return { success: false, error: 'Failed to fetch user data' }
    }
  }

  const logout = async (callBackend = true) => {
    // 1. Call backend logout (optional)
    if (callBackend && refreshToken.value) {
      try {
        await authApi.logout(refreshToken.value)
      } catch (error) {
        // Even if backend call fails, continue with local cleanup
        console.error('Backend logout failed:', error)
      }
    }

    // 2. Clear local state
    clearAuthData()

    // 3. Broadcast logout to other tabs (if supported)
    if (typeof BroadcastChannel !== 'undefined') {
      const bc = new BroadcastChannel('auth')
      bc.postMessage({ type: 'logout' })
      bc.close()
    }
  }

  const initializeFromStorage = () => {
    const storedToken = localStorage.getItem('access_token')
    const storedRefreshToken = localStorage.getItem('refresh_token')
    const storedUser = localStorage.getItem('user')

    if (storedToken && storedRefreshToken && storedUser) {
      accessToken.value = storedToken
      refreshToken.value = storedRefreshToken
      try {
        user.value = JSON.parse(storedUser)
      } catch (e) {
        clearAuthData()
      }
    }
  }

  const restoreSession = async (): Promise<boolean> => {
    // Load from localStorage
    const storedAccessToken = localStorage.getItem('access_token')
    const storedRefreshToken = localStorage.getItem('refresh_token')
    const storedUser = localStorage.getItem('user')
    const storedQuota = localStorage.getItem('quota')

    if (!storedAccessToken || !storedRefreshToken) {
      return false
    }

    // Parse stored user and quota
    try {
      if (storedUser) user.value = JSON.parse(storedUser)
      if (storedQuota) quota.value = JSON.parse(storedQuota)
    } catch (e) {
      clearAuthData()
      return false
    }

    // Check if access token is expired
    try {
      const payload = JSON.parse(atob(storedAccessToken.split('.')[1]))
      const expiresAt = payload.exp * 1000
      const now = Date.now()

      if (expiresAt > now) {
        // Access token still valid, restore directly
        accessToken.value = storedAccessToken
        refreshToken.value = storedRefreshToken
        return true
      } else {
        // Access token expired, try to refresh
        refreshToken.value = storedRefreshToken
        const result = await refreshAccessToken()
        if (result.success) {
          // Refresh successful, fetch current user info
          await fetchCurrentUser()
          return true
        } else {
          // Refresh failed, clear state
          clearAuthData()
          return false
        }
      }
    } catch (error) {
      // Error parsing token or refreshing
      clearAuthData()
      return false
    }
  }

  return {
    // State
    user,
    accessToken,
    refreshToken,
    quota,
    // Computed
    isAuthenticated,
    // Actions
    sendOTP,
    verifyOTP,
    passwordLogin,
    refreshAccessToken,
    fetchCurrentUser,
    logout,
    initializeFromStorage,
    restoreSession,
    clearAuthData,
  }
})

