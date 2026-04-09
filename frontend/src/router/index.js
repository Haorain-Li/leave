import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        redirect: '/dashboard'
      },
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '工作台' }
      },
      {
        path: 'leave/apply',
        name: 'LeaveApply',
        component: () => import('@/views/leave/Apply.vue'),
        meta: { title: '请假申请' }
      },
      {
        path: 'leave/my',
        name: 'MyLeaves',
        component: () => import('@/views/leave/MyLeaves.vue'),
        meta: { title: '我的请假' }
      },
      {
        path: 'approval/pending',
        name: 'PendingApproval',
        component: () => import('@/views/approval/Pending.vue'),
        meta: { title: '待审批', requiresManager: true }
      },
      {
        path: 'approval/history',
        name: 'ApprovalHistory',
        component: () => import('@/views/approval/History.vue'),
        meta: { title: '审批历史', requiresManager: true }
      },
      {
        path: 'user/profile',
        name: 'Profile',
        component: () => import('@/views/user/Profile.vue'),
        meta: { title: '个人中心' }
      },
      {
        path: 'user/manage',
        name: 'UserManage',
        component: () => import('@/views/user/Manage.vue'),
        meta: { title: '用户管理', requiresAdmin: true }
      },
      {
        path: 'calendar/team',
        name: 'TeamCalendar',
        component: () => import('@/views/calendar/TeamCalendar.vue'),
        meta: { title: '团队日历' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()

  if (to.meta.requiresAuth !== false && !userStore.isLoggedIn) {
    next('/login')
  } else if (to.meta.requiresAdmin && !userStore.isAdmin) {
    next('/dashboard')
  } else if (to.meta.requiresManager && !userStore.isManager) {
    next('/dashboard')
  } else if (to.path === '/login' && userStore.isLoggedIn) {
    next('/dashboard')
  } else {
    next()
  }
})

export default router
