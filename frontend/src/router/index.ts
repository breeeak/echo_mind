import {
  createRouter,
  createWebHistory,
  type NavigationGuardNext,
  type RouteLocationNormalized,
} from 'vue-router'
import { useAuthStore } from '@/stores/authStore'

type GuardContext = {
  isAuthenticated: boolean
  hasQuota: boolean
}

const evaluateContext = (): GuardContext => {
  const authStore = useAuthStore()
  
  return {
    isAuthenticated: authStore.isAuthenticated,
    hasQuota: authStore.quota ? authStore.quota.remaining > 0 : true,
  }
}

const beforeEach = (to: RouteLocationNormalized, from: RouteLocationNormalized, next: NavigationGuardNext) => {
  const { isAuthenticated, hasQuota } = evaluateContext()

  const requiresAuth = Boolean(to.meta?.requiresAuth)
  const requiresQuota = Boolean(to.meta?.requiresQuota)

  // Redirect to dashboard if already logged in and trying to access login page
  if (to.path === '/login' && isAuthenticated) {
    return next({ path: '/dashboard' })
  }

  if (requiresAuth && !isAuthenticated) {
    return next({ path: '/login', query: { redirect: to.fullPath } })
  }

  if (requiresQuota && !hasQuota) {
    return next({ path: '/quota-exhausted', query: { redirect: to.fullPath } })
  }

  next()
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('@/views/HomeView.vue'),
      meta: { requiresAuth: false, requiresQuota: false },
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('@/features/auth/LoginView.vue'),
      meta: { requiresAuth: false, requiresQuota: false },
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: () => import('@/views/HomeView.vue'), // TODO: Create DashboardView
      meta: { requiresAuth: true, requiresQuota: false },
    },
    {
      path: '/quota-exhausted',
      name: 'quota-exhausted',
      component: () => import('@/views/HomeView.vue'),
      meta: { requiresAuth: true, requiresQuota: false },
    },
  ],
})

router.beforeEach(beforeEach)

export default router

