import api from './index'

export const userApi = {
  login(data) {
    console.log('Login request data:', data)
    console.log('Login request URL:', '/users/login/')
    return api.post('/users/login/', data)
  },

  logout() {
    return api.post('/users/users/logout/')
  },

  getMe() {
    return api.get('/users/users/me/')
  },

  getList(params) {
    return api.get('/users/users/', { params })
  },

  create(data) {
    return api.post('/users/users/', data)
  },

  update(id, data) {
    return api.patch(`/users/users/${id}/`, data)
  },

  delete(id) {
    return api.delete(`/users/users/${id}/`)
  },

  getLeaveRecord(year) {
    return api.get('/users/users/leave_record/', { params: { year } })
  }
}

export const departmentApi = {
  getList() {
    return api.get('/users/departments/')
  },

  create(data) {
    return api.post('/users/departments/', data)
  }
}
