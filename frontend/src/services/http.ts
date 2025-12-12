import axios, { type AxiosInstance, type AxiosRequestConfig, type AxiosError } from 'axios'

export type RequestContext = {
  requestId: string
}

export type RequestHook = (
  config: AxiosRequestConfig,
  context: RequestContext,
) => AxiosRequestConfig | Promise<AxiosRequestConfig>

export interface ApiClientOptions {
  authHook?: RequestHook
  quotaHook?: RequestHook
  /**
   * Custom generator for requestId; defaults to buildRequestId()
   */
  requestIdFactory?: () => string
  /**
   * Enable auto token refresh on 401 (default: false for public clients)
   */
  enableTokenRefresh?: boolean
}

export const buildRequestId = (): string => {
  if (typeof crypto !== 'undefined' && 'randomUUID' in crypto) {
    return crypto.randomUUID()
  }
  return `req_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 10)}`
}

// Token refresh state management
let isRefreshing = false
let failedQueue: Array<{
  resolve: (token: string) => void
  reject: (error: any) => void
}> = []

const processQueue = (error: any, token: string | null = null) => {
  failedQueue.forEach((prom) => {
    if (error) {
      prom.reject(error)
    } else {
      prom.resolve(token!)
    }
  })
  failedQueue = []
}

/**
 * Create a preconfigured Axios client with requestId and hook slots
 * for auth/quota interceptors.
 */
export const createApiClient = (
  baseURL: string,
  options: ApiClientOptions = {},
): AxiosInstance => {
  const instance = axios.create({
    baseURL,
  })

  // Request interceptor
  instance.interceptors.request.use(async (config) => {
    const requestId = options.requestIdFactory?.() ?? buildRequestId()
    const context: RequestContext = { requestId }
    config.headers = {
      ...(config.headers || {}),
      'X-Request-Id': requestId,
    }

    if (options.authHook) {
      config = await options.authHook(config, context)
    }
    if (options.quotaHook) {
      config = await options.quotaHook(config, context)
    }

    return config
  })

  // Response interceptor (with 401 auto-refresh)
  if (options.enableTokenRefresh) {
    instance.interceptors.response.use(
      (response) => response,
      async (error: AxiosError) => {
        const originalRequest: any = error.config

        // Only handle 401 errors and avoid infinite loops
        if (error.response?.status === 401 && !originalRequest._retry) {
          if (isRefreshing) {
            // Another request is already refreshing, queue this one
            return new Promise((resolve, reject) => {
              failedQueue.push({ resolve, reject })
            })
              .then((token) => {
                originalRequest.headers['Authorization'] = 'Bearer ' + token
                return instance(originalRequest)
              })
              .catch((err) => Promise.reject(err))
          }

          originalRequest._retry = true
          isRefreshing = true

          try {
            // Import authStore dynamically to avoid circular dependencies
            const { useAuthStore } = await import('@/stores/authStore')
            const authStore = useAuthStore()

            // Attempt token refresh
            const result = await authStore.refreshAccessToken()

            if (result.success && authStore.accessToken) {
              // Update authorization header with new token
              originalRequest.headers['Authorization'] =
                'Bearer ' + authStore.accessToken

              // Process queued requests
              processQueue(null, authStore.accessToken)

              // Retry original request
              return instance(originalRequest)
            } else {
              // Refresh failed
              throw new Error('Token refresh failed')
            }
          } catch (refreshError) {
            // Refresh failed, clear auth and reject all queued requests
            processQueue(refreshError, null)

            // Import router dynamically
            const { default: router } = await import('@/router')
            const { useAuthStore } = await import('@/stores/authStore')
            const authStore = useAuthStore()

            authStore.clearAuthData()
            router.push({
              path: '/login',
              query: { redirect: router.currentRoute.value.fullPath },
            })

            return Promise.reject(refreshError)
          } finally {
            isRefreshing = false
          }
        }

        return Promise.reject(error)
      }
    )
  }

  return instance
}
