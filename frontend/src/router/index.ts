import { createRouter, createWebHashHistory } from 'vue-router'
import MainView from '@/views/MainView.vue'

// 生产环境由 pywebview 内置服务加载 /index.html，
// 使用 hash 路由才能稳定匹配到主页面。
const router = createRouter({
  history: createWebHashHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'main',
      component: MainView,
    },
  ],
})

export default router
