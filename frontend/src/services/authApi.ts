/**
 * Authentication API service
 */
import { createApiClient } from './http'
import type {
  SendOTPRequest,
  SendOTPResponse,
  VerifyOTPRequest,
  PasswordLoginRequest,
  LoginResponse,
  RefreshTokenRequest,
  TokenData,
  ApiResponse,
  User,
  QuotaInfo,
} from '@/types/auth'

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

// Create API client without auth hook (for public endpoints)
const publicClient = createApiClient(apiBaseUrl)

// Create API client with auth hook (for protected endpoints)
const createAuthClient = () => {
  return createApiClient(apiBaseUrl, {
    authHook: async (config) => {
      const token = localStorage.getItem('access_token')
      if (token) {
        config.headers = {
          ...config.headers,
          Authorization: `Bearer ${token}`,
        }
      }
      return config
    },
    enableTokenRefresh: true, // Enable automatic token refresh on 401
  })
}

export const authApi = {
  /**
   * Send OTP code to phone or email
   */
  async sendOTP(type: 'phone' | 'email', identifier: string): Promise<SendOTPResponse> {
    const request: SendOTPRequest = { type, identifier }
    const { data } = await publicClient.post<ApiResponse<SendOTPResponse>>(
      '/api/v1/auth/send-otp',
      request
    )
    return data.data
  },

  /**
   * Verify OTP and login
   */
  async verifyOTP(
    type: 'phone' | 'email',
    identifier: string,
    code: string
  ): Promise<LoginResponse> {
    const request: VerifyOTPRequest = { type, identifier, code }
    const { data } = await publicClient.post<ApiResponse<LoginResponse>>(
      '/api/v1/auth/verify-otp',
      request
    )
    return data.data
  },

  /**
   * Password login (development/test only)
   */
  async passwordLogin(identifier: string, password: string): Promise<LoginResponse> {
    const request: PasswordLoginRequest = { identifier, password }
    const { data } = await publicClient.post<ApiResponse<LoginResponse>>(
      '/api/v1/auth/password/login',
      request
    )
    return data.data
  },

  /**
   * Refresh access token
   */
  async refreshToken(refreshToken: string): Promise<TokenData> {
    const request: RefreshTokenRequest = { refresh_token: refreshToken }
    const { data } = await publicClient.post<ApiResponse<TokenData>>(
      '/api/v1/auth/refresh',
      request
    )
    return data.data
  },

  /**
   * Get current user info
   */
  async getCurrentUser(): Promise<{ user: User; quota: QuotaInfo }> {
    const authClient = createAuthClient()
    const { data } = await authClient.get<
      ApiResponse<{ user: User; quota: QuotaInfo }>
    >('/api/v1/auth/me')
    return data.data
  },

  /**
   * Logout user (revoke tokens)
   */
  async logout(refreshToken?: string): Promise<{ message: string }> {
    const authClient = createAuthClient()
    const { data } = await authClient.post<ApiResponse<{ message: string }>>(
      '/api/v1/auth/logout',
      { refresh_token: refreshToken }
    )
    return data.data
  },
}

