<template>
  <nav class="w-56 bg-gray-900 text-white flex flex-col shrink-0">
    <div class="p-4 border-b border-gray-700">
      <h1 class="text-lg font-bold text-blue-400">运动相机助手</h1>
      <p class="text-xs text-gray-400 mt-1">公众号自动更新系统</p>
    </div>
    <div class="flex-1 py-4 space-y-1 px-2">
      <router-link
        v-for="item in navItems"
        :key="item.path"
        :to="item.path"
        class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors"
        :class="$route.path === item.path ? 'bg-blue-600 text-white' : 'text-gray-300 hover:bg-gray-800 hover:text-white'"
      >
        <span class="text-lg">{{ item.icon }}</span>
        <span>{{ item.label }}</span>
      </router-link>
    </div>
    <div class="p-3 border-t border-gray-700 text-xs text-gray-500 space-y-1">
      <div class="flex items-center gap-2">
        <span class="w-2 h-2 rounded-full" :class="statusColor"></span>
        <span>{{ statusText }}</span>
      </div>
      <div>DeepSeek: {{ deepseekReady ? '已配置' : '未配置' }}</div>
    </div>
  </nav>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { getHealth } from '../api/client'

const navItems = [
  { path: '/', label: '仪表盘', icon: '📊' },
  { path: '/articles', label: '文章管理', icon: '📝' },
  { path: '/articles/new', label: '生成新文章', icon: '✨' },
  { path: '/images', label: '图片搜索', icon: '🖼️' },
  { path: '/schedule', label: '定时任务', icon: '⏰' },
  { path: '/settings', label: '系统设置', icon: '⚙️' },
]

const statusOk = ref(false)
const deepseekReady = ref(false)

const statusColor = computed(() => statusOk.value ? 'bg-green-400' : 'bg-red-400')
const statusText = computed(() => statusOk.value ? 'API 正常' : 'API 异常')

onMounted(async () => {
  try {
    const { data } = await getHealth()
    statusOk.value = data.status === 'ok'
    deepseekReady.value = data.deepseek_configured
  } catch { /* ignore */ }
})
</script>
