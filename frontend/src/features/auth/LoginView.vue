<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100 px-4">
    <div class="w-full max-w-md">
      <div class="bg-white rounded-2xl shadow-xl p-8">
        <!-- Logo and Title -->
        <div class="text-center mb-8">
          <h1 class="text-3xl font-bold text-gray-900 mb-2">EchoMind</h1>
          <p class="text-gray-600">欢迎回来</p>
        </div>

        <!-- Development Mode Alert -->
        <DevModeAlert v-if="isDev" class="mb-6" />

        <!-- Login Mode Tabs -->
        <div class="mb-6">
          <div class="flex border-b border-gray-200">
            <button
              @click="loginMode = 'otp'"
              :class="[
                'flex-1 py-3 text-sm font-medium transition-colors',
                loginMode === 'otp'
                  ? 'border-b-2 border-indigo-600 text-indigo-600'
                  : 'text-gray-500 hover:text-gray-700'
              ]"
            >
              验证码登录
            </button>
            <button
              v-if="isDev"
              @click="loginMode = 'password'"
              :class="[
                'flex-1 py-3 text-sm font-medium transition-colors',
                loginMode === 'password'
                  ? 'border-b-2 border-indigo-600 text-indigo-600'
                  : 'text-gray-500 hover:text-gray-700'
              ]"
            >
              密码登录 (测试)
            </button>
          </div>
        </div>

        <!-- OTP Login Form -->
        <OTPLoginForm v-if="loginMode === 'otp'" @success="handleLoginSuccess" />

        <!-- Password Login Form -->
        <PasswordLoginForm v-else-if="loginMode === 'password'" @success="handleLoginSuccess" />
      </div>

      <!-- Footer -->
      <div class="text-center mt-6 text-sm text-gray-600">
        <p>登录即表示您同意我们的服务条款和隐私政策</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import OTPLoginForm from './components/OTPLoginForm.vue'
import PasswordLoginForm from './components/PasswordLoginForm.vue'
import DevModeAlert from './components/DevModeAlert.vue'

const router = useRouter()
const isDev = import.meta.env.DEV
const loginMode = ref<'otp' | 'password'>('otp')

const handleLoginSuccess = () => {
  // Redirect to dashboard or previous page
  const redirect = router.currentRoute.value.query.redirect as string
  router.push(redirect || '/dashboard')
}
</script>



