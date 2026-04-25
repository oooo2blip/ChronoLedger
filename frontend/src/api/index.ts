import axios, { type AxiosInstance } from 'axios'
import type {
  User,
  Project,
  Task,
  Tag,
  TimeEntry,
  DashboardStats,
  ProjectStats,
  Report,
  LoginForm,
  RegisterForm
} from '@/types'

const api: AxiosInstance = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const authApi = {
  login: (data: LoginForm) => api.post('/login', data),
  register: (data: RegisterForm) => api.post('/register', data),
  getProfile: () => api.get<User>('/user'),
  updateProfile: (data: Partial<User>) => api.put<User>('/user', data)
}

export const projectApi = {
  getAll: () => api.get<Project[]>('/projects'),
  getById: (id: number) => api.get<Project>(`/projects/${id}`),
  create: (data: Partial<Project>) => api.post<Project>('/projects', data),
  update: (id: number, data: Partial<Project>) => api.put<Project>(`/projects/${id}`, data),
  delete: (id: number) => api.delete(`/projects/${id}`)
}

export const taskApi = {
  getByProject: (projectId: number) => api.get<Task[]>(`/projects/${projectId}/tasks`),
  create: (projectId: number, data: Partial<Task>) => api.post<Task>(`/projects/${projectId}/tasks`, data),
  update: (id: number, data: Partial<Task>) => api.put<Task>(`/tasks/${id}`, data),
  delete: (id: number) => api.delete(`/tasks/${id}`)
}

export const tagApi = {
  getAll: () => api.get<Tag[]>('/tags')
}

export interface PaginatedResponse<T> {
  total: number
  total_hours: number
  offset: number | null
  limit: number | null
  sort_by: string
  sort_order: string
  data: T[]
}

export const timeEntryApi = {
  getAll: (params?: {
    start_date?: string
    end_date?: string
    project_id?: number
    task_id?: number
    tags?: string[]
    offset?: number
    limit?: number
    sort_by?: string
    sort_order?: string
  }) => {
    const queryParams = new URLSearchParams()
    
    if (params?.start_date) {
      queryParams.append('start_date', params.start_date)
    }
    if (params?.end_date) {
      queryParams.append('end_date', params.end_date)
    }
    if (params?.project_id) {
      queryParams.append('project_id', String(params.project_id))
    }
    if (params?.task_id) {
      queryParams.append('task_id', String(params.task_id))
    }
    if (params?.tags && params.tags.length > 0) {
      params.tags.forEach(tag => {
        queryParams.append('tags', tag)
      })
    }
    if (params?.offset !== undefined && params.offset !== null) {
      queryParams.append('offset', String(params.offset))
    }
    if (params?.limit !== undefined && params.limit !== null) {
      queryParams.append('limit', String(params.limit))
    }
    if (params?.sort_by) {
      queryParams.append('sort_by', params.sort_by)
    }
    if (params?.sort_order) {
      queryParams.append('sort_order', params.sort_order)
    }
    
    const queryString = queryParams.toString()
    const url = queryString ? `/time-entries?${queryString}` : '/time-entries'
    
    return api.get<PaginatedResponse<TimeEntry>>(url)
  },
  getById: (id: number) => api.get<TimeEntry>(`/time-entries/${id}`),
  create: (data: {
    start_time: string
    end_time: string
    task_id: number
    notes?: string
  }) => api.post<TimeEntry>('/time-entries', data),
  update: (id: number, data: Partial<{
    start_time: string
    end_time: string
    task_id: number
    notes: string
  }>) => api.put<TimeEntry>(`/time-entries/${id}`, data),
  delete: (id: number) => api.delete(`/time-entries/${id}`)
}

export const statsApi = {
  getDashboard: () => api.get<DashboardStats>('/stats/dashboard'),
  getProjectStats: (period: 'week' | 'month') => api.get<ProjectStats>('/stats/projects', { params: { period } }),
  getReport: (params?: {
    start_date?: string
    end_date?: string
    type?: 'weekly' | 'monthly'
  }) => api.get<Report>('/stats/report', { params })
}

export default api
