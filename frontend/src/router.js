import { createRouter, createWebHashHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'Dashboard', component: () => import('./views/Dashboard.vue') },
  { path: '/articles', name: 'ArticleList', component: () => import('./views/ArticleList.vue') },
  { path: '/articles/new', name: 'ArticleNew', component: () => import('./views/ArticleEditor.vue') },
  { path: '/articles/:id', name: 'ArticleEdit', component: () => import('./views/ArticleEditor.vue') },
  { path: '/images', name: 'ImageSearch', component: () => import('./views/ImageSearch.vue') },
  { path: '/schedule', name: 'Schedule', component: () => import('./views/Schedule.vue') },
  { path: '/settings', name: 'Settings', component: () => import('./views/Settings.vue') },
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
})

export default router
