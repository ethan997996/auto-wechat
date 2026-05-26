<template>
  <div class="p-6 max-w-7xl mx-auto">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl font-bold">{{ isNew ? '生成新文章' : '编辑文章' }}</h2>
      <div class="flex gap-2" v-if="!isNew && article.id">
        <button @click="saveArticle" class="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700">保存修改</button>
        <button @click="uploadToDraft" :disabled="wechatLoading" class="px-4 py-2 bg-purple-600 text-white rounded-lg text-sm hover:bg-purple-700 disabled:opacity-50">上传草稿</button>
        <button @click="showPreviewDialog = true" :disabled="!article.wechat_media_id" class="px-4 py-2 bg-green-600 text-white rounded-lg text-sm hover:bg-green-700 disabled:opacity-50">预览/发布</button>
      </div>
    </div>

    <!-- NEW: Generation Wizard -->
    <div v-if="isNew && !article.id" class="bg-white rounded-lg shadow-sm border p-6 mb-6">
      <h3 class="font-semibold mb-4">选择内容模板和主题</h3>
      <!-- Template Selector -->
      <div class="grid grid-cols-5 gap-3 mb-4">
        <div v-for="tmpl in templates" :key="tmpl.content_type"
          @click="selectedType = tmpl.content_type"
          class="border-2 rounded-lg p-3 text-center cursor-pointer transition-all"
          :class="selectedType === tmpl.content_type ? 'border-blue-500 bg-blue-50' : 'border-gray-200 hover:border-gray-300'">
          <div class="text-xl mb-1">{{ typeIcon(tmpl.content_type) }}</div>
          <div class="text-sm font-medium">{{ tmpl.label }}</div>
        </div>
      </div>
      <!-- Topic (dropdown or custom) -->
      <div class="grid grid-cols-2 gap-4 mb-4">
        <div>
          <label class="block text-sm font-medium text-gray-600 mb-1">文章主题</label>
          <select v-model="selectedTopic" class="w-full border rounded-lg px-3 py-2 text-sm">
            <option value="">— 随机选择 —</option>
            <option v-for="t in availableTopics" :key="t" :value="t">{{ t }}</option>
          </select>
        </div>
        <div>
          <label class="block text-sm font-medium text-gray-600 mb-1">相机品牌</label>
          <select v-model="selectedBrand" class="w-full border rounded-lg px-3 py-2 text-sm">
            <option value="">— 随机选择 —</option>
            <option v-for="b in brands" :key="b" :value="b">{{ b }}</option>
          </select>
        </div>
      </div>
      <div class="flex gap-3">
        <button @click="startGeneration" :disabled="generating" class="px-6 py-2.5 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 text-sm font-medium">
          {{ generating ? '生成中...' : '开始生成文章' }}
        </button>
      </div>
      <!-- Progress -->
      <GenerationProgress v-if="generating" :progress="genProgress" :message="genMessage" :step="genStep" class="mt-4" />
    </div>

    <!-- EDIT MODE: Split pane editor -->
    <div v-if="article.id" class="flex gap-4" style="height: calc(100vh - 140px);">
      <!-- Left: Markdown Editor -->
      <div class="flex-1 bg-white rounded-lg shadow-sm border overflow-hidden flex flex-col">
        <div class="px-4 py-2 border-b bg-gray-50 text-sm font-medium">Markdown 编辑</div>
        <textarea v-model="article.content_markdown" class="flex-1 p-4 resize-none outline-none text-sm font-mono leading-relaxed" placeholder="文章内容..."></textarea>
      </div>
      <!-- Right: Preview -->
      <div class="flex-1 bg-white rounded-lg shadow-sm border overflow-hidden flex flex-col">
        <div class="px-4 py-2 border-b bg-gray-50 text-sm font-medium flex justify-between items-center">
          <span>微信预览</span>
          <button @click="refreshPreview" class="text-xs text-blue-600 hover:underline">刷新预览</button>
        </div>
        <div class="flex-1 overflow-auto p-4 bg-gray-100">
          <div class="bg-white max-w-sm mx-auto shadow-sm min-h-full p-4" v-html="article.content_html || '<p class=\'text-gray-400\'>暂无内容</p>'"></div>
        </div>
      </div>
    </div>

    <!-- Preview/Publish Dialog -->
    <div v-if="showPreviewDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div class="bg-white rounded-xl p-6 w-96 shadow-xl">
        <h3 class="font-semibold text-lg mb-4">预览与发布</h3>
        <div class="mb-3">
          <label class="block text-sm text-gray-600 mb-1">预览微信号</label>
          <input v-model="previewWxname" class="w-full border rounded-lg px-3 py-2 text-sm" placeholder="输入要接收预览的微信号/OpenID" />
        </div>
        <div class="flex gap-2">
          <button @click="sendPreview" :disabled="wechatLoading" class="flex-1 px-4 py-2 bg-purple-600 text-white rounded-lg text-sm hover:bg-purple-700 disabled:opacity-50">
            {{ wechatLoading ? '发送中...' : '发送预览' }}
          </button>
          <button @click="publish" :disabled="wechatLoading" class="flex-1 px-4 py-2 bg-green-600 text-white rounded-lg text-sm hover:bg-green-700 disabled:opacity-50">
            {{ wechatLoading ? '发布中...' : '直接发布' }}
          </button>
        </div>
        <button @click="showPreviewDialog = false" class="mt-3 w-full px-4 py-2 border rounded-lg text-sm hover:bg-gray-50">取消</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getTemplates, startGeneration as apiStartGeneration, getGenerationStatus, getArticle, updateArticle, uploadDraft, previewArticle, publishArticle } from '../api/client'
import GenerationProgress from '../components/GenerationProgress.vue'

const route = useRoute()
const router = useRouter()

const isNew = computed(() => route.name === 'ArticleNew')
const article = ref({ id: '', title: '', content_markdown: '', content_html: '', content_type: 'product_review', status: '', wechat_media_id: '', cover_image_url: '' })
const templates = ref([])
const selectedType = ref('product_review')
const selectedTopic = ref('')
const selectedBrand = ref('')
const brands = ref(['GoPro', 'DJI', 'Insta360', 'AKASO'])
const generating = ref(false)
const genProgress = ref(0)
const genMessage = ref('')
const genStep = ref('')
const taskId = ref('')
const wechatLoading = ref(false)
const showPreviewDialog = ref(false)
const previewWxname = ref('')

const availableTopics = computed(() => {
  if (!selectedType.value) return []
  // Hardcoded sample topics for the UI dropdown
  const topics = {
    product_review: ['GoPro Hero 13 Black 深度评测', 'DJI Action 5 Pro 实测体验', 'Insta360 X4 值得买吗', 'AKASO Brave 8 性价比评测'],
    usage_tips: ['防抖设置完全指南', '滑雪拍摄参数设置', '水下拍摄技巧', 'Vlog收音方案详解', '运动相机隐藏功能'],
    comparison: ['GoPro Hero 13 vs DJI Action 5 Pro', 'Insta360 X4 vs GoPro Max', '千元运动相机大横评', '运动相机 vs 手机防抖'],
    outdoor_scenario: ['滑雪拍摄全纪录', '潜水拍摄攻略', '骑行318川藏线', '冲浪拍摄入门', '跳伞拍摄全攻略'],
    industry_news: ['2025年运动相机市场趋势', 'GoPro最新财报解读', '8K运动相机要来了吗', 'AI功能成为新战场'],
  }
  return topics[selectedType.value] || []
})

const typeIcon = (t) => ({ product_review: '⭐', usage_tips: '💡', comparison: '⚖️', outdoor_scenario: '🏔️', industry_news: '📰' }[t] || '📝')

async function startGeneration() {
  generating.value = true
  genProgress.value = 0
  genMessage.value = '正在启动...'
  try {
    const { data } = await apiStartGeneration({
      content_type: selectedType.value,
      topic: selectedTopic.value || undefined,
      brand: selectedBrand.value || undefined,
    })
    taskId.value = data.task_id
    pollProgress()
  } catch (e) {
    generating.value = false
    alert('启动生成失败: ' + (e.response?.data?.detail || e.message))
  }
}

function pollProgress() {
  const interval = setInterval(async () => {
    try {
      const { data } = await getGenerationStatus(taskId.value)
      genProgress.value = data.progress
      genMessage.value = data.message
      genStep.value = data.step
      if (data.status === 'completed' && data.article_id) {
        clearInterval(interval)
        generating.value = false
        router.push(`/articles/${data.article_id}`)
      } else if (data.status === 'failed') {
        clearInterval(interval)
        generating.value = false
        alert('生成失败: ' + data.error)
      }
    } catch {
      clearInterval(interval)
      generating.value = false
    }
  }, 1000)
}

async function saveArticle() {
  try {
    await updateArticle(article.value.id, {
      title: article.value.title,
      content_markdown: article.value.content_markdown,
      content_type: article.value.content_type,
    })
    alert('保存成功')
  } catch (e) {
    alert('保存失败: ' + (e.response?.data?.detail || e.message))
  }
}

function refreshPreview() {
  // Trigger a save which re-renders HTML
  if (article.value.id) saveArticle()
}

async function uploadToDraft() {
  wechatLoading.value = true
  try {
    const { data } = await uploadDraft(article.value.id)
    article.value.wechat_media_id = data.media_id
    article.value.status = 'previewed'
    alert('草稿上传成功! media_id: ' + data.media_id)
  } catch (e) {
    alert('上传失败: ' + (e.response?.data?.detail || e.message))
  }
  wechatLoading.value = false
}

async function sendPreview() {
  wechatLoading.value = true
  try {
    const { data } = await previewArticle(article.value.id, previewWxname.value)
    if (data.errcode && data.errcode !== 0) {
      alert('微信预览失败 [' + data.errcode + ']: ' + (data.errmsg || '未知错误'))
    } else {
      alert('预览已发送，请检查微信。\n微信返回: ' + JSON.stringify(data))
    }
  } catch (e) {
    alert('预览请求失败: ' + (e.response?.data?.detail || e.message))
  }
  wechatLoading.value = false
}

async function publish() {
  if (!confirm('确定要发布这篇文章吗？发布后不可撤回。')) return
  wechatLoading.value = true
  try {
    await publishArticle(article.value.id)
    article.value.status = 'published'
    alert('发布成功!')
    showPreviewDialog.value = false
  } catch (e) {
    alert('发布失败: ' + (e.response?.data?.detail || e.message))
  }
  wechatLoading.value = false
}

onMounted(async () => {
  try {
    const { data } = await getTemplates()
    templates.value = data
  } catch { /* ignore */ }

  if (!isNew.value && route.params.id) {
    try {
      const { data } = await getArticle(route.params.id)
      article.value = data
    } catch { /* ignore */ }
  }
})
</script>
