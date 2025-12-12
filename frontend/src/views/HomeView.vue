<template>
  <div class="min-h-screen bg-gray-50">
    <!-- Top Navigation Bar with Logout -->
    <nav class="bg-white shadow-sm border-b">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between items-center h-16">
          <div class="flex items-center">
            <h1 class="text-xl font-bold text-indigo-600">EchoMind</h1>
          </div>
          
          <!-- User Info and Logout -->
          <div class="flex items-center space-x-4" v-if="authStore.isAuthenticated">
            <div class="text-sm text-gray-700">
              <span class="font-medium">{{ userDisplay }}</span>
              <span class="text-gray-500 ml-2">({{ authStore.user?.role }})</span>
            </div>
            <button
              @click="handleLogout"
              :disabled="isLoggingOut"
              class="px-4 py-2 text-sm font-medium text-white bg-red-600 hover:bg-red-700 rounded-md transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {{ isLoggingOut ? '登出中...' : '登出' }}
            </button>
          </div>
          
          <!-- Login Link if not authenticated -->
          <div v-else>
            <button
              @click="goToLogin"
              class="px-4 py-2 text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 rounded-md transition-colors"
            >
              登录
            </button>
          </div>
        </div>
      </div>
    </nav>

    <!-- Main Content -->
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <section class="space-y-6">
        <div class="space-y-2">
          <p class="text-sm text-gray-600">EchoMind Starter</p>
          <h1 class="text-3xl font-semibold text-gray-900">初始化完成，准备接入功能模块</h1>
          <p class="text-base text-gray-600">
            前端脚手架已包含 Router、Pinia、Tailwind、shadcn-vue 变量与 Capacitor 依赖。可在 features 目录下按业务域扩展。
          </p>
        </div>

        <!-- Session Info Card (for testing) -->
        <div v-if="authStore.isAuthenticated" class="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <h3 class="text-lg font-semibold text-blue-900 mb-2">🔐 会话信息（测试用）</h3>
          <div class="space-y-1 text-sm text-blue-800">
            <p><strong>用户ID:</strong> {{ authStore.user?.id }}</p>
            <p><strong>Access Token:</strong> {{ accessTokenPreview }}</p>
            <p><strong>Refresh Token:</strong> {{ refreshTokenPreview }}</p>
            <p><strong>额度:</strong> {{ authStore.quota?.remaining }}/{{ authStore.quota?.total }}</p>
          </div>
          <div class="mt-3 text-xs text-blue-600">
            💡 提示：点击上方"登出"按钮测试登出功能，或等待token过期测试自动刷新
          </div>
        </div>

        <div class="grid gap-4 md:grid-cols-3">
          <article class="rounded-lg border bg-white p-4 shadow-sm">
            <h2 class="text-lg font-medium">请求拦截</h2>
            <p class="text-sm text-gray-600">requestId 已在 http 客户端中自动注入，并预留鉴权/额度 Hook。</p>
          </article>
          <article class="rounded-lg border bg-white p-4 shadow-sm">
            <h2 class="text-lg font-medium">目录基线</h2>
            <p class="text-sm text-gray-600">feature-first 结构已创建，按 auth/cards/review/srs/quota/notifications/dashboard 分类。</p>
          </article>
          <article class="rounded-lg border bg-white p-4 shadow-sm">
            <h2 class="text-lg font-medium">多端准备</h2>
            <p class="text-sm text-gray-600">Capacitor iOS/Android 目录已就绪，后续可接入原生能力。</p>
          </article>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'

const router = useRouter()
const authStore = useAuthStore()
const isLoggingOut = ref(false)

const userDisplay = computed(() => {
  return authStore.user?.phone || authStore.user?.email || '用户'
})

const accessTokenPreview = computed(() => {
  const token = authStore.accessToken
  if (!token) return '未登录'
  return token.substring(0, 20) + '...'
})

const refreshTokenPreview = computed(() => {
  const token = authStore.refreshToken
  if (!token) return '未登录'
  return token.substring(0, 20) + '...'
})

const handleLogout = async () => {
  if (isLoggingOut.value) return
  
  isLoggingOut.value = true
  try {
    await authStore.logout(true) // true = 调用后端
    router.push('/login')
  } catch (error) {
    console.error('登出失败:', error)
    // 即使失败也跳转登录页（本地已清理）
    router.push('/login')
  } finally {
    isLoggingOut.value = false
  }
}

const goToLogin = () => {
  router.push('/login')
}
</script>

