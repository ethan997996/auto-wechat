<template>
  <div class="p-6 max-w-6xl mx-auto">
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl font-bold">文章管理</h2>
      <router-link to="/articles/new" class="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 text-sm">
        + 生成新文章
      </router-link>
    </div>

    <!-- Filters -->
    <div class="flex gap-3 mb-4 flex-wrap">
      <select v-model="filters.status" @change="fetchArticles" class="border rounded-lg px-3 py-2 text-sm bg-white">
        <option value="">全部状态</option>
        <option value="draft">草稿</option>
        <option value="scheduled">已排期</option>
        <option value="previewed">已预览</option>
        <option value="published">已发布</option>
      </select>
      <select v-model="filters.content_type" @change="fetchArticles" class="border rounded-lg px-3 py-2 text-sm bg-white">
        <option value="">全部类型</option>
        <option value="product_review">产品评测</option>
        <option value="usage_tips">使用技巧</option>
        <option value="comparison">对比横评</option>
        <option value="outdoor_scenario">户外场景</option>
        <option value="industry_news">行业资讯</option>
      </select>
      <input v-model="filters.q" @keyup.enter="fetchArticles" placeholder="搜索标题..." class="border rounded-lg px-3 py-2 text-sm flex-1 min-w-[200px]" />
    </div>

    <!-- Table -->
    <div class="bg-white rounded-lg shadow-sm border overflow-hidden">
      <div v-if="loading" class="px-5 py-10 text-center text-gray-400">加载中...</div>
      <div v-else-if="!articles.length" class="px-5 py-10 text-center text-gray-400">暂无文章</div>
      <div v-else class="divide-y">
        <div v-for="a in articles" :key="a.id" class="px-5 py-3 flex items-center justify-between hover:bg-gray-50 cursor-pointer" @click="$router.push(`/articles/${a.id}`)">
          <div class="flex-1 min-w-0">
            <div class="text-sm font-medium text-gray-800 truncate">{{ a.title }}</div>
            <div class="flex gap-2 mt-1">
              <span class="text-xs text-gray-400">{{ a.created_at?.slice(0, 10) }}</span>
              <span class="text-xs px-1.5 py-0.5 rounded bg-gray-100 text-gray-500">{{ typeLabel(a.content_type) }}</span>
            </div>
          </div>
          <div class="flex items-center gap-3 shrink-0 ml-4">
            <span :class="statusBadge(a.status)" class="text-xs px-2 py-0.5 rounded-full">{{ statusLabel(a.status) }}</span>
            <button v-if="a.status === 'draft'" @click.stop="handleDelete(a.id)" class="text-red-400 hover:text-red-600 text-sm">删除</button>
          </div>
        </div>
      </div>
      <!-- Pagination -->
      <div v-if="total > size" class="px-5 py-3 flex justify-between items-center text-sm border-t">
        <span class="text-gray-400">共 {{ total }} 篇</span>
        <div class="flex gap-2">
          <button :disabled="page <= 1" @click="page--; fetchArticles()" class="px-3 py-1 border rounded disabled:opacity-30">上一页</button>
          <button :disabled="page * size >= total" @click="page++; fetchArticles()" class="px-3 py-1 border rounded disabled:opacity-30">下一页</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getArticles, deleteArticle } from '../api/client'

const articles = ref([])
const loading = ref(true)
const total = ref(0)
const page = ref(1)
const size = ref(20)
const filters = ref({ status: '', content_type: '', q: '' })

const statusBadge = (s) => ({
  draft: 'bg-gray-100 text-gray-600', scheduled: 'bg-blue-100 text-blue-600',
  previewed: 'bg-purple-100 text-purple-600', published: 'bg-green-100 text-green-600',
  failed: 'bg-red-100 text-red-600',
}[s] || 'bg-gray-100 text-gray-600')

const statusLabel = (s) => ({ draft: '草稿', scheduled: '已排期', previewed: '已预览', published: '已发布', failed: '失败' }[s] || s)
const typeLabel = (t) => ({ product_review: '产品评测', usage_tips: '使用技巧', comparison: '对比横评', outdoor_scenario: '户外场景', industry_news: '行业资讯' }[t] || t)

async function fetchArticles() {
  loading.value = true
  try {
    const params = { page: page.value, size: size.value }
    if (filters.value.status) params.status = filters.value.status
    if (filters.value.content_type) params.content_type = filters.value.content_type
    if (filters.value.q) params.q = filters.value.q
    const { data } = await getArticles(params)
    articles.value = data.items
    total.value = data.total
  } catch { /* ignore */ }
  loading.value = false
}

async function handleDelete(id) {
  if (!confirm('确定删除这篇文章？')) return
  try {
    await deleteArticle(id)
    fetchArticles()
  } catch { /* ignore */ }
}

onMounted(fetchArticles)
</script>
