<template>
  <div class="p-6 max-w-6xl mx-auto">
    <h2 class="text-2xl font-bold mb-6">仪表盘</h2>

    <!-- Stats Cards -->
    <div class="grid grid-cols-4 gap-4 mb-8">
      <div class="bg-white rounded-lg p-5 shadow-sm border">
        <div class="text-sm text-gray-500">文章总数</div>
        <div class="text-3xl font-bold text-gray-800 mt-1">{{ stats.total_articles }}</div>
      </div>
      <div class="bg-white rounded-lg p-5 shadow-sm border">
        <div class="text-sm text-gray-500">草稿</div>
        <div class="text-3xl font-bold text-yellow-600 mt-1">{{ stats.draft_count }}</div>
      </div>
      <div class="bg-white rounded-lg p-5 shadow-sm border">
        <div class="text-sm text-gray-500">已发布</div>
        <div class="text-3xl font-bold text-green-600 mt-1">{{ stats.published_count }}</div>
      </div>
      <div class="bg-white rounded-lg p-5 shadow-sm border">
        <div class="text-sm text-gray-500">Token 用量</div>
        <div class="text-3xl font-bold text-blue-600 mt-1">{{ (stats.total_tokens_used / 1000).toFixed(1) }}k</div>
      </div>
    </div>

    <!-- Quick Actions -->
    <div class="flex gap-3 mb-8">
      <router-link to="/articles/new" class="bg-blue-600 text-white px-5 py-2.5 rounded-lg hover:bg-blue-700 transition-colors text-sm font-medium">
        ✨ 生成新文章
      </router-link>
      <router-link to="/schedule" class="bg-white border px-5 py-2.5 rounded-lg hover:bg-gray-50 transition-colors text-sm font-medium">
        ⏰ 查看定时任务
      </router-link>
    </div>

    <!-- Recent Articles -->
    <div class="bg-white rounded-lg shadow-sm border">
      <div class="px-5 py-3 border-b flex justify-between items-center">
        <h3 class="font-semibold">最近文章</h3>
        <router-link to="/articles" class="text-sm text-blue-600 hover:underline">查看全部</router-link>
      </div>
      <div v-if="stats.recent_articles?.length" class="divide-y">
        <div v-for="a in stats.recent_articles" :key="a.id" class="px-5 py-3 flex items-center justify-between hover:bg-gray-50">
          <div class="flex-1 min-w-0">
            <router-link :to="`/articles/${a.id}`" class="text-sm font-medium text-gray-800 hover:text-blue-600 truncate block">
              {{ a.title }}
            </router-link>
            <div class="text-xs text-gray-400 mt-1">{{ a.created_at?.slice(0, 10) }}</div>
          </div>
          <span :class="statusBadge(a.status)" class="text-xs px-2 py-0.5 rounded-full shrink-0 ml-3">
            {{ statusLabel(a.status) }}
          </span>
        </div>
      </div>
      <div v-else class="px-5 py-10 text-center text-gray-400 text-sm">
        暂无文章，点击上方按钮生成第一篇
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getDashboardStats } from '../api/client'

const stats = ref({ total_articles: 0, draft_count: 0, published_count: 0, scheduled_count: 0, total_tokens_used: 0, recent_articles: [] })

const statusBadge = (s) => ({
  draft: 'bg-gray-100 text-gray-600',
  scheduled: 'bg-blue-100 text-blue-600',
  previewed: 'bg-purple-100 text-purple-600',
  published: 'bg-green-100 text-green-600',
  failed: 'bg-red-100 text-red-600',
}[s] || 'bg-gray-100 text-gray-600')

const statusLabel = (s) => ({
  draft: '草稿', scheduled: '已排期', previewed: '已预览', published: '已发布', failed: '失败',
}[s] || s)

onMounted(async () => {
  try {
    const { data } = await getDashboardStats()
    stats.value = data
  } catch { /* ignore */ }
})
</script>
