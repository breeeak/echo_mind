<template>
  <form @submit.prevent="handleSubmit" class="space-y-4">
    <!-- Identifier Input -->
    <div>
      <label class="block text-sm font-medium text-gray-700 mb-2">
        手机号或邮箱
      </label>
      <input
        v-model="identifier"
        type="text"
        placeholder="请输入手机号或邮箱"
        class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-shadow"
        :disabled="loading"
      />
      <p v-if="identifierError" class="mt-1 text-sm text-red-600">{{ identifierError }}</p>
    </div>

    <!-- Password Input -->
    <div>
      <label class="block text-sm font-medium text-gray-700 mb-2">
        密码
      </label>
      <input
        v-model="password"
        type="password"
        placeholder="请输入密码"
        class="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-shadow"
        :disabled="loading"
      />
      <p v-if="passwordError" class="mt-1 text-sm text-red-600">{{ passwordError }}</p>
    </div>

    <!-- Error Message -->
    <div v-if="errorMessage" class="p-3 bg-red-50 border border-red-200 rounded-lg">
      <p class="text-sm text-red-800">{{ errorMessage }}</p>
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

const identifier = ref('')
const password = ref('')
const loading = ref(false)
const identifierError = ref('')
const passwordError = ref('')
const errorMessage = ref('')

// Validation
const isFormValid = computed(() => {
  return identifier.value.length > 0 && password.value.length > 0
})

// Watch for input changes to clear errors
watch([identifier, password], () => {
  identifierError.value = ''
  passwordError.value = ''
  errorMessage.value = ''
})

// Submit form
const handleSubmit = async () => {
  identifierError.value = ''
  passwordError.value = ''
  errorMessage.value = ''

  if (!identifier.value) {
    identifierError.value = '请输入手机号或邮箱'
    return
  }

  if (!password.value) {
    passwordError.value = '请输入密码'
    return
  }

  loading.value = true

  const result = await authStore.passwordLogin(identifier.value, password.value)

  loading.value = false

  if (result.success) {
    emit('success')
  } else {
    errorMessage.value = result.error || '登录失败'
  }
}
</script>



