import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000
})

// ============ 目录 API ============

export function getTree() {
  return api.get('/tree')
}

export function getDirectories() {
  return api.get('/directories')
}

export function createDirectory(data) {
  return api.post('/directories', data)
}

export function updateDirectory(id, data) {
  return api.put(`/directories/${id}`, data)
}

export function deleteDirectory(id) {
  return api.delete(`/directories/${id}`)
}

// ============ 笔记 API ============

export function getNotes(directoryId) {
  return api.get('/notes', { params: { directory_id: directoryId } })
}

export function getNote(id) {
  return api.get(`/notes/${id}`)
}

export function createNote(data) {
  return api.post('/notes', data)
}

export function updateNote(id, data) {
  return api.put(`/notes/${id}`, data)
}

export function deleteNote(id) {
  return api.delete(`/notes/${id}`)
}

export function moveNote(id, directoryId) {
  return api.put(`/notes/${id}/move`, { directory_id: directoryId })
}

export function searchNotes(keyword) {
  return api.get('/notes/search', { params: { keyword } })
}

export default api
