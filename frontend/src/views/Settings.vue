<template>
  <div class="p-6 max-w-2xl mx-auto">
    <h2 class="text-2xl font-bold mb-6">系统设置</h2>

    <!-- WeChat Credentials -->
    <div class="bg-white rounded-lg shadow-sm border p-5 mb-4">
      <div class="flex items-center justify-between mb-4">
        <h3 class="font-semibold">微信公众号凭证</h3>
        <span :class="wechatStatus.connected ? 'text-green-600' : 'text-red-500'" class="text-xs flex items-center gap-1">
          <span class="w-2 h-2 rounded-full inline-block" :class="wechatStatus.connected ? 'bg-green-500' : 'bg-red-500'"></span>
          {{ wechatStatus.connected ? '已连接' : '未连接' }}
        </span>
      </div>
      <div class="text-sm text-gray-500 mb-2">在 config/.env 文件中配置 WECHAT_APP_ID 和 WECHAT_APP_SECRET</div>
      <button @click="checkWeChat" class="px-4 py-2 border rounded-lg text-sm hover:bg-gray-50">测试连接</button>
    </div>

    <!-- DeepSeek API -->
    <div class="bg-white rounded-lg shadow-sm border p-5 mb-4">
      <div class="flex items-center justify-between mb-4">
        <h3 class="font-semibold">DeepSeek API</h3>
        <span class="text-xs flex items-center gap-1" :class="health.deepseek_configured ? 'text-green-600' : 'text-red-500'">
          <span class="w-2 h-2 rounded-full inline-block" :class="health.deepseek_configured ? 'bg-green-500' : 'bg-red-500'"></span>
          {{ health.deepseek_configured ? '已配置' : '未配置' }}
        </span>
      </div>
      <div class="text-sm text-gray-500 mb-2">在 config/.env 文件中配置 DEEPSEEK_API_KEY</div>
    </div>

    <!-- Unsplash API -->
    <div class="bg-white rounded-lg shadow-sm border p-5 mb-4">
      <div class="flex items-center justify-between mb-4">
        <h3 class="font-semibold">Unsplash 图片 API</h3>
        <span class="text-xs flex items-center gap-1" :class="health.unsplash_configured ? 'text-green-600' : 'text-red-500'">
          <span class="w-2 h-2 rounded-full inline-block" :class="health.unsplash_configured ? 'bg-green-500' : 'bg-red-500'"></span>
          {{ health.unsplash_configured ? '已配置' : '未配置' }}
        </span>
      </div>
      <div class="text-sm text-gray-500 mb-2">在 config/.env 文件中配置 UNSPLASH_ACCESS_KEY</div>
      <div class="text-xs text-gray-400">免费获取: <a href="https://unsplash.com/developers" target="_blank" class="text-blue-500 hover:underline">https://unsplash.com/developers</a></div>
    </div>

    <!-- Auto Publish -->
    <div class="bg-white rounded-lg shadow-sm border p-5 mb-4">
      <h3 class="font-semibold mb-2">自动发布</h3>
      <div class="text-sm text-gray-500 mb-2">在 config/.env 中设置 AUTO_PUBLISH_ENABLED=true 开启自动发布（默认关闭以保障内容质量）</div>
      <span class="text-xs px-2 py-0.5 rounded-full bg-yellow-100 text-yellow-700">当前: {{ health.auto_publish ? '已开启' : '未开启（需手动确认发布）' }}</span>
    </div>

    <div class="bg-gray-50 rounded-lg p-4 text-sm text-gray-500">
      <strong>配置文件位置：</strong><code class="bg-gray-200 px-1.5 py-0.5 rounded text-xs">config/.env</code><br/>
      修改配置后需要重启服务生效。
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getHealth, checkWeChatStatus } from '../api/client'

const health = ref({ deepseek_configured: false, wechat_configured: false, unsplash_configured: false, auto_publish: false })
const wechatStatus = ref({ connected: false })

async function checkWeChat() {
  try {
    const { data } = await checkWeChatStatus()
    wechatStatus.value = { connected: data.token_valid }
    alert(data.token_valid ? '微信连接正常！' : '微信连接失败: ' + (data.error || '未配置'))
  } catch (e) {
    alert('检查失败')
  }
}

onMounted(async () => {
  try {
    const { data } = await getHealth()
    health.value = data
  } catch { /* ignore */ }
  checkWeChat()
})
</script>
