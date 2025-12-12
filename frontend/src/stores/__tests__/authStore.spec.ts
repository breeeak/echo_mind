import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useAuthStore } from '../authStore'
import { authApi } from '@/services/authApi'
import type { LoginResponse } from '@/types/auth'

// Mock authApi
vi.mock('@/services/authApi', () => ({
  authApi: {
    sendOTP: vi.fn(),
    verifyOTP: vi.fn(),
    passwordLogin: vi.fn(),
    refreshToken: vi.fn(),
    getCurrentUser: vi.fn(),
  },
}))

describe('Auth Store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
    vi.clearAllMocks()
  })

  it('should initialize with null user and tokens', () => {
    const store = useAuthStore()
    
    expect(store.user).toBeNull()
    expect(store.accessToken).toBeNull()
    expect(store.refreshToken).toBeNull()
    expect(store.isAuthenticated).toBe(false)
  })

  it('should send OTP successfully', async () => {
    const store = useAuthStore()
    const mockResponse = {
      message: '验证码已发送',
      expires_in: 300,
      code: '123456',
    }
    
    vi.mocked(authApi.sendOTP).mockResolvedValue(mockResponse)
    
    const result = await store.sendOTP('phone', '13800138000')
    
    expect(result.success).toBe(true)
    expect(result.data).toEqual(mockResponse)
    expect(authApi.sendOTP).toHaveBeenCalledWith('phone', '13800138000')
  })

  it('should handle send OTP error', async () => {
    const store = useAuthStore()
    
    vi.mocked(authApi.sendOTP).mockRejectedValue({
      response: { data: { error: { message: '请求过于频繁' } } },
    })
    
    const result = await store.sendOTP('phone', '13800138000')
    
    expect(result.success).toBe(false)
    expect(result.error).toBe('请求过于频繁')
  })

  it('should verify OTP and set auth data', async () => {
    const store = useAuthStore()
    const mockLoginResponse: LoginResponse = {
      access_token: 'test_access_token',
      refresh_token: 'test_refresh_token',
      token_type: 'bearer',
      user: {
        id: '123',
        phone: '13800138000',
        email: null,
        role: 'free',
        is_active: true,
        created_at: '2025-01-01T00:00:00',
        updated_at: '2025-01-01T00:00:00',
      },
      quota: {
        total: 10,
        used: 0,
        remaining: 10,
      },
    }
    
    vi.mocked(authApi.verifyOTP).mockResolvedValue(mockLoginResponse)
    
    const result = await store.verifyOTP('phone', '13800138000', '123456')
    
    expect(result.success).toBe(true)
    expect(store.user).toEqual(mockLoginResponse.user)
    expect(store.accessToken).toBe('test_access_token')
    expect(store.refreshToken).toBe('test_refresh_token')
    expect(store.isAuthenticated).toBe(true)
    expect(localStorage.getItem('access_token')).toBe('test_access_token')
  })

  it('should handle verify OTP error', async () => {
    const store = useAuthStore()
    
    vi.mocked(authApi.verifyOTP).mockRejectedValue({
      response: { data: { error: { message: '验证码错误' } } },
    })
    
    const result = await store.verifyOTP('phone', '13800138000', '654321')
    
    expect(result.success).toBe(false)
    expect(result.error).toBe('验证码错误')
    expect(store.isAuthenticated).toBe(false)
  })

  it('should password login successfully', async () => {
    const store = useAuthStore()
    const mockLoginResponse: LoginResponse = {
      access_token: 'test_access_token',
      refresh_token: 'test_refresh_token',
      token_type: 'bearer',
      user: {
        id: '123',
        phone: '13800138000',
        email: null,
        role: 'free',
        is_active: true,
        created_at: '2025-01-01T00:00:00',
        updated_at: '2025-01-01T00:00:00',
      },
      quota: {
        total: 10,
        used: 0,
        remaining: 10,
      },
    }
    
    vi.mocked(authApi.passwordLogin).mockResolvedValue(mockLoginResponse)
    
    const result = await store.passwordLogin('13800138000', 'test123')
    
    expect(result.success).toBe(true)
    expect(store.isAuthenticated).toBe(true)
  })

  it('should logout and clear auth data', () => {
    const store = useAuthStore()
    
    // Set some auth data
    store.accessToken = 'test_token'
    store.refreshToken = 'test_refresh'
    localStorage.setItem('access_token', 'test_token')
    
    store.logout()
    
    expect(store.user).toBeNull()
    expect(store.accessToken).toBeNull()
    expect(store.refreshToken).toBeNull()
    expect(localStorage.getItem('access_token')).toBeNull()
  })

  it('should initialize from localStorage', () => {
    const mockUser = {
      id: '123',
      phone: '13800138000',
      email: null,
      role: 'free',
      is_active: true,
      created_at: '2025-01-01T00:00:00',
      updated_at: '2025-01-01T00:00:00',
    }
    
    localStorage.setItem('access_token', 'stored_access_token')
    localStorage.setItem('refresh_token', 'stored_refresh_token')
    localStorage.setItem('user', JSON.stringify(mockUser))
    
    const store = useAuthStore()
    store.initializeFromStorage()
    
    expect(store.accessToken).toBe('stored_access_token')
    expect(store.refreshToken).toBe('stored_refresh_token')
    expect(store.user).toEqual(mockUser)
  })
})



