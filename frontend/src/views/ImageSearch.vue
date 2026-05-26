<template>
  <div class="p-6 max-w-6xl mx-auto">
    <h2 class="text-2xl font-bold mb-6">图片搜索</h2>

    <!-- Search -->
    <div class="flex gap-2 mb-6">
      <input v-model="query" @keyup.enter="search" placeholder="搜索运动相机相关图片..." class="flex-1 border rounded-lg px-4 py-2.5 text-sm" />
      <button @click="search" :disabled="loading" class="px-5 py-2.5 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700 disabled:opacity-50">
        {{ loading ? '搜索中...' : '搜索' }}
      </button>
    </div>

    <!-- Tags for quick search -->
    <div class="flex gap-2 flex-wrap mb-6">
      <button v-for="tag in quickTags" :key="tag" @click="query = tag; search()" class="px-3 py-1.5 bg-gray-100 hover:bg-gray-200 rounded-full text-xs text-gray-600 transition-colors">
        {{ tag }}
      </button>
    </div>

    <!-- Results Grid -->
    <div v-if="photos.length" class="grid grid-cols-4 gap-4">
      <div v-for="photo in photos" :key="photo.id" class="bg-white rounded-lg shadow-sm border overflow-hidden group cursor-pointer hover:shadow-md transition-shadow" @click="download(photo)">
        <div class="aspect-video bg-gray-100 overflow-hidden">
          <img :src="photo.url_small" :alt="photo.description" class="w-full h-full object-cover group-hover:scale-105 transition-transform" loading="lazy" />
        </div>
        <div class="p-2 text-xs text-gray-500 flex justify-between items-center">
          <span class="truncate">by {{ photo.photographer }}</span>
          <span class="text-blue-500 opacity-0 group-hover:opacity-100 transition-opacity">下载</span>
        </div>
      </div>
    </div>

    <div v-if="!photos.length && !loading && searched" class="text-center py-10 text-gray-400">
      未找到相关图片
    </div>

    <div v-if="downloading" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div class="bg-white rounded-xl p-8 text-center">
        <div class="animate-pulse text-lg mb-2">正在下载处理图片...</div>
        <div class="text-sm text-gray-400">裁剪并优化为微信规格</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { searchImages, downloadImage } from '../api/client'

const query = ref('运动相机')
const photos = ref([])
const loading = ref(false)
const searched = ref(false)
const downloading = ref(false)

const quickTags = ['运动相机', '户外运动', '滑雪', '潜水', '骑行', '冲浪', 'GoPro', '登山', '极限运动', '旅行']

async function search() {
  if (!query.value.trim()) return
  loading.value = true
  searched.value = true
  try {
    const { data } = await searchImages({ query: query.value, per_page: 12 })
    photos.value = data.results
  } catch (e) {
    alert('搜索失败: ' + (e.response?.data?.detail || e.message))
  }
  loading.value = false
}

async function download(photo) {
  downloading.value = true
  try {
    const { data } = await downloadImage({
      url: photo.url_regular,
      width: 900,
      height: 500,
      crop: true,
    })
    downloading.value = false
    alert('图片已下载到: ' + data.local_path)
  } catch (e) {
    downloading.value = false
    alert('下载失败: ' + (e.response?.data?.detail || e.message))
  }
}
</script>
