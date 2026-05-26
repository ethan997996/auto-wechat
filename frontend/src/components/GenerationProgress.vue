<template>
  <div class="bg-gray-50 rounded-lg p-4 border">
    <div class="flex items-center justify-between mb-2">
      <span class="text-sm font-medium text-gray-700">{{ stepLabel }}</span>
      <span class="text-sm text-gray-400">{{ progress }}%</span>
    </div>
    <div class="w-full bg-gray-200 rounded-full h-2.5 mb-2">
      <div class="bg-blue-600 h-2.5 rounded-full transition-all duration-500" :style="{ width: progress + '%' }"></div>
    </div>
    <div class="text-xs text-gray-400">{{ message }}</div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  progress: { type: Number, default: 0 },
  message: { type: String, default: '' },
  step: { type: String, default: '' },
})

const stepLabel = computed(() => {
  const labels = {
    selecting_topic: '选择内容策略',
    generating_outline: '生成文章大纲',
    generating_article: '撰写全文',
    processing_images: '搜索配图',
    converting_html: '转换微信格式',
    saving: '保存文章',
  }
  return labels[props.step] || '处理中...'
})
</script>
