<template>
  <div class="flex h-screen bg-gray-50">
    <NavSidebar />
    <main class="flex-1 overflow-auto">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import NavSidebar from './components/NavSidebar.vue'
</script>
