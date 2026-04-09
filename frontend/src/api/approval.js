import api from './index'

export const approvalApi = {
  approve(data) {
    return api.post('/approvals/records/', data)
  },

  getHistory(params) {
    return api.get('/approvals/records/', { params })
  },

  getNotifications(params) {
    return api.get('/approvals/notifications/', { params })
  },

  getUnreadCount() {
    return api.get('/approvals/notifications/unread_count/')
  },

  markNotificationRead(id) {
    return api.post(`/approvals/notifications/${id}/mark_read/`)
  },

  markAllRead() {
    return api.post('/approvals/notifications/mark_all_read/')
  }
}
