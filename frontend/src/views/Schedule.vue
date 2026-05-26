<template>
  <div class="p-6 max-w-4xl mx-auto">
    <h2 class="text-2xl font-bold mb-6">定时任务管理</h2>

    <!-- Default Schedules -->
    <div class="space-y-3 mb-8">
      <div v-for="job in jobs" :key="job.id" class="bg-white rounded-lg shadow-sm border p-4 flex items-center justify-between">
        <div>
          <div class="font-medium text-gray-800">{{ typeLabel(job.content_type) }}</div>
          <div class="text-sm text-gray-400 mt-0.5">
            定时: {{ job.cron }} {{ job.next_run ? '| 下次运行: ' + new Date(job.next_run).toLocaleString('zh-CN') : '' }}
          </div>
        </div>
        <div class="flex gap-2">
          <button @click="runNow(job.id)" :disabled="running === job.id" class="px-3 py-1.5 bg-green-50 text-green-600 border border-green-200 rounded text-xs hover:bg-green-100 disabled:opacity-50">
            {{ running === job.id ? '执行中...' : '立即运行' }}
          </button>
        </div>
      </div>
    </div>

    <div class="bg-amber-50 border border-amber-200 rounded-lg p-4 text-sm text-amber-700">
      <strong>提示：</strong>默认自动生成但<strong>不会自动发布</strong>。生成的文章会保存为草稿，需要人工确认后再发布到公众号。
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getSchedules, runScheduleNow } from '../api/client'

const jobs = ref([])
const running = ref('')

const typeLabel = (t) => ({ product_review: '产品评测', usage_tips: '使用技巧', comparison: '对比横评', outdoor_scenario: '户外场景', industry_news: '行业资讯' }[t] || t)

async function runNow(jobId) {
  running.value = jobId
  try {
    await runScheduleNow(jobId)
    alert('定时任务已触发，文章生成中，请稍后在文章管理中查看。')
  } catch (e) {
    alert('触发失败: ' + (e.response?.data?.detail || e.message))
  }
  running.value = ''
}

onMounted(async () => {
  try {
    const { data } = await getSchedules()
    jobs.value = data
  } catch { /* ignore */ }
})
</script>
