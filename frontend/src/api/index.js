import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 添加请求拦截器，获取CSRF token
api.interceptors.request.use(
  config => {
    // 从cookie中获取CSRF token
    const csrfToken = document.cookie.match(/csrftoken=([^;]+)/)?.[1]
    if (csrfToken) {
      config.headers['X-CSRFToken'] = csrfToken
      config.headers['X-XSRF-TOKEN'] = csrfToken
    }
    // 确保withCredentials为true
    config.withCredentials = true
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

api.interceptors.response.use(
  response => response,
  error => {
    const message = error.response?.data?.error || error.message || '请求失败'
    ElMessage.error(message)
    return Promise.reject(error)
  }
)

export default api
