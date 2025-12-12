<script setup lang="ts">
import { RouterView } from 'vue-router'
</script>

<template>
  <div class="min-h-screen bg-background text-foreground">
    <header class="border-b bg-card">
      <div class="container mx-auto flex items-center justify-between px-4 py-4">
        <div class="flex items-center gap-3">
          <span class="text-xl font-semibold">EchoMind</span>
          <span class="rounded-full bg-secondary px-3 py-1 text-xs text-secondary-foreground">Starter</span>
        </div>
        <div class="text-sm text-muted-foreground">Vue + Vite + Tailwind + shadcn-vue + Capacitor</div>
      </div>
    </header>
    <main class="container mx-auto px-4 py-8">
      <RouterView />
    </main>
  </div>
</template>
