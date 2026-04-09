import api from './index'

export const leaveApi = {
  getTypes() {
    return api.get('/leaves/types/')
  },

  getMyRequests(params) {
    return api.get('/leaves/requests/my_requests/', { params })
  },

  getPendingApproval(params) {
    return api.get('/leaves/requests/pending_approval/', { params })
  },

  getDepartmentRequests(params) {
    return api.get('/leaves/requests/department_requests/', { params })
  },

  getRequestList(params) {
    return api.get('/leaves/requests/', { params })
  },

  createRequest(data) {
    return api.post('/leaves/requests/', data)
  },

  submitRequest(id) {
    return api.post(`/leaves/requests/${id}/submit/`)
  },

  cancelRequest(id) {
    return api.post(`/leaves/requests/${id}/cancel/`)
  },

  approveRequest(id) {
    return api.post(`/leaves/requests/${id}/approve/`)
  },

  rejectRequest(id) {
    return api.post(`/leaves/requests/${id}/reject/`)
  },

  getRequestDetail(id) {
    return api.get(`/leaves/requests/${id}/`)
  },

  getTeamRequests(params) {
    return api.get('/leaves/requests/team_requests/', { params })
  }
}
