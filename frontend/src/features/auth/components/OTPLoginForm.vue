<template>
  <form @submit.prevent="handleSubmit" class="space-y-4">
    <!-- Type Selector -->
    <div class="flex space-x-2 bg-gray-100 rounded-lg p-1">
      <button
        type="button"
        @click="otpType = 'phone'"
        :class="[
          'flex-1 py-2 text-sm font-medium rounded-md transition-colors',
          otpType === 'phone'
            ? 'bg-white text-gray-900 shadow-sm'
            : 'text-gray-600 hover:text-gray-900'
        ]"
      >
        手机号
      </button>
      <button
        type="button"
        @click="otpType = 'email'"
        :class="[
          'flex-1 py-2 text-sm font-medium rounded-md transition-colors',
          otpType === 'email'
            ? 'bg-white text-gray-900 shadow-sm'
            : 'text-gray-600 hover:text-gray-900'
        ]"
      >
        邮箱
      </button>
    </div>

    <!-- Identifier Input -->
    <div>
      <label class="block text-sm font-medium text-gray-700 mb-2">
        {{ otpType === 'phone' ? '手机号' : '邮箱地址' }}
      </label>
      <input
        v-model="identifier"
        :type="otpType === 'phone' ? 'tel' : 'email'"
        :placeholder="otpType === 'phone' ? '请输入手机号' : '请输入邮箱地址'"
        class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-shadow"
        :disabled="loading"
      />
      <p v-if="identifierError" class="mt-1 text-sm text-red-600">{{ identifierError }}</p>
    </div>

    <!-- OTP Input -->
    <div>
      <label class="block text-sm font-medium text-gray-700 mb-2">
        验证码
      </label>
      <div class="flex space-x-2">
        <input
          v-model="code"
          type="text"
          placeholder="请输入6位验证码"
          maxlength="6"
          pattern="\d{6}"
          class="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-shadow"
          :disabled="loading"
        />
        <button
          type="button"
          @click="handleSendOTP"
          :disabled="loading || countdown > 0 || !isIdentifierValid"
          class="px-6 py-3 bg-gray-100 text-gray-700 rounded-lg font-medium hover:bg-gray-200 disabled:bg-gray-50 disabled:text-gray-400 disabled:cursor-not-allowed transition-colors whitespace-nowrap"
        >
          {{ countdown > 0 ? `${countdown}s` : '发送验证码' }}
        </button>
      </div>
      <p v-if="codeError" class="mt-1 text-sm text-red-600">{{ codeError }}</p>
    </div>

    <!-- Error Message -->
    <div v-if="errorMessage" class="p-3 bg-red-50 border border-red-200 rounded-lg">
      <p class="text-sm text-red-800">{{ errorMessage }}</p>
    </div>

    <!-- Success Message -->
    <div v-if="successMessage" class="p-3 bg-green-50 border border-green-200 rounded-lg">
      <p class="text-sm text-green-800">{{ successMessage }}</p>
    </div>

    <!-- Submit Button -->
    <button
      type="submit"
      :disabled="loading || !isFormValid"
      class="w-full py-3 bg-indigo-600 text-white rounded-lg font-medium hover:bg-indigo-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
    >
      {{ loading ? '登录中...' : '登录' }}
    </button>
  </form>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useAuthStore } from '@/stores/authStore'

const emit = defineEmits<{
  (e: 'success'): void
}>()

const authStore = useAuthStore()

const otpType = ref<'phone' | 'email'>('phone')
const identifier = ref('')
const code = ref('')
const loading = ref(false)
const countdown = ref(0)
const identifierError = ref('')
const codeError = ref('')
const errorMessage = ref('')
const successMessage = ref('')

// Validation
const isIdentifierValid = computed(() => {
  if (otpType.value === 'phone') {
    return /^1[3-9]\d{9}$/.test(identifier.value)
  } else {
    return /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/.test(identifier.value)
  }
})

const isCodeValid = computed(() => {
  return /^\d{6}$/.test(code.value)
})

const isFormValid = computed(() => {
  return isIdentifierValid.value && isCodeValid.value
})

// Watch for identifier changes to clear errors
watch(identifier, () => {
  identifierError.value = ''
  errorMessage.value = ''
})

watch(code, () => {
  codeError.value = ''
  errorMessage.value = ''
})

// Send OTP
const handleSendOTP = async () => {
  identifierError.value = ''
  errorMessage.value = ''
  successMessage.value = ''

  if (!isIdentifierValid.value) {
    identifierError.value = otpType.value === 'phone' ? '请输入有效的手机号' : '请输入有效的邮箱地址'
    return
  }

  loading.value = true

  const result = await authStore.sendOTP(otpType.value, identifier.value)

  loading.value = false

  if (result.success) {
    successMessage.value = result.data?.message || '验证码已发送'
    
    // Start countdown
    countdown.value = 60
    const timer = setInterval(() => {
      countdown.value--
      if (countdown.value <= 0) {
        clearInterval(timer)
      }
    }, 1000)

    // Auto-fill code in development mode
    if (result.data?.code) {
      code.value = result.data.code
    }
  } else {
    errorMessage.value = result.error || '发送验证码失败'
  }
}

// Submit form
const handleSubmit = async () => {
  identifierError.value = ''
  codeError.value = ''
  errorMessage.value = ''

  if (!isIdentifierValid.value) {
    identifierError.value = otpType.value === 'phone' ? '请输入有效的手机号' : '请输入有效的邮箱地址'
    return
  }

  if (!isCodeValid.value) {
    codeError.value = '请输入6位数字验证码'
    return
  }

  loading.value = true

  const result = await authStore.verifyOTP(otpType.value, identifier.value, code.value)

  loading.value = false

  if (result.success) {
    emit('success')
  } else {
    errorMessage.value = result.error || '登录失败'
  }
}
</script>



