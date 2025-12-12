/**
 * Authentication related types
 */

export interface User {
  id: string
  phone: string | null
  email: string | null
  role: 'free' | 'vip' | 'admin'
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface QuotaInfo {
  total: number
  used: number
  remaining: number
}

export interface LoginResponse {
  access_token: string
  refresh_token: string
  token_type: string
  user: User
  quota: QuotaInfo
}

export interface TokenData {
  access_token: string
  refresh_token: string
  token_type: string
}

export type OTPType = 'phone' | 'email'

export interface SendOTPRequest {
  type: OTPType
  identifier: string
}

export interface SendOTPResponse {
  message: string
  expires_in: number
  code?: string // Only in development mode
}

export interface VerifyOTPRequest {
  type: OTPType
  identifier: string
  code: string
}

export interface PasswordLoginRequest {
  identifier: string
  password: string
}

export interface RefreshTokenRequest {
  refresh_token: string
}

export interface ApiResponse<T> {
  data: T
  requestId: string
}

export interface ApiError {
  code: string
  message: string
  details?: any
}

export interface ApiErrorResponse {
  error: ApiError
  requestId: string
}



