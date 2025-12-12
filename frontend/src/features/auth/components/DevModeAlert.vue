<template>
  <div class="bg-blue-50 border border-blue-200 rounded-lg p-4">
    <div class="flex items-start">
      <div class="flex-shrink-0">
        <svg class="h-5 w-5 text-blue-400" fill="currentColor" viewBox="0 0 20 20">
          <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd"/>
        </svg>
      </div>
      <div class="ml-3 flex-1">
        <h3 class="text-sm font-medium text-blue-800">🚀 开发模式</h3>
        <div class="mt-2 text-sm text-blue-700">
          <p class="mb-2">
            <strong>验证码固定为：</strong>
            <code class="px-2 py-1 bg-blue-100 rounded font-mono text-blue-900">123456</code>
          </p>
          <div>
            <strong>测试账户：</strong>
            <ul class="list-disc list-inside mt-1 space-y-1">
              <li>
                <code class="font-mono text-sm">13800138000</code> / 
                <code class="font-mono text-sm">test123</code> - 普通用户
              </li>
              <li>
                <code class="font-mono text-sm">vip@echomind.com</code> / 
                <code class="font-mono text-sm">vip123</code> - VIP用户
              </li>
              <li>
                <code class="font-mono text-sm">admin@echomind.com</code> / 
                <code class="font-mono text-sm">admin123</code> - 管理员
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
// Development mode information component
</script>



