import axios from 'axios'

const client = axios.create({
  baseURL: '/api/v1',
  timeout: 120000,
})

// Generation
export const startGeneration = (data) => client.post('/generate/start', data)
export const getGenerationStatus = (taskId) => client.get(`/generate/status/${taskId}`)

// Articles
export const getArticles = (params) => client.get('/articles', { params })
export const getArticle = (id) => client.get(`/articles/${id}`)
export const updateArticle = (id, data) => client.put(`/articles/${id}`, data)
export const deleteArticle = (id) => client.delete(`/articles/${id}`)

// WeChat
export const checkWeChatStatus = () => client.get('/wechat/credentials/status')
export const uploadDraft = (id) => client.post(`/wechat/articles/${id}/upload-draft`)
export const previewArticle = (id, wxname) => client.post(`/wechat/articles/${id}/preview`, { wxname })
export const publishArticle = (id) => client.post(`/wechat/articles/${id}/publish`)

// Images
export const searchImages = (params) => client.get('/images/search', { params })
export const downloadImage = (data) => client.post('/images/download', data)

// Templates
export const getTemplates = () => client.get('/templates')

// Schedules
export const getSchedules = () => client.get('/schedules')
export const createSchedule = (data) => client.post('/schedules', data)
export const deleteSchedule = (id) => client.delete(`/schedules/${id}`)
export const runScheduleNow = (id) => client.post(`/schedules/${id}/run-now`)

// Dashboard
export const getDashboardStats = () => client.get('/dashboard/stats')

// Health
export const getHealth = () => client.get('/health')

export default client
