import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { User, LoginForm, RegisterForm } from '@/types'
import { authApi } from '@/api'

export const useUserStore = defineStore('user', () => {
  const user = ref<User | null>(null)
  const token = ref<string | null>(localStorage.getItem('token'))
  const isLoading = ref(false)

  const isLoggedIn = computed(() => !!token.value && !!user.value)

  function setUser(u: User | null) {
    user.value = u
    if (u) {
      localStorage.setItem('user', JSON.stringify(u))
    } else {
      localStorage.removeItem('user')
    }
  }

  function setToken(t: string | null) {
    token.value = t
    if (t) {
      localStorage.setItem('token', t)
    } else {
      localStorage.removeItem('token')
    }
  }

  async function login(form: LoginForm) {
    isLoading.value = true
    try {
      const response = await authApi.login(form)
      const data = response.data as any
      setToken(data.access_token)
      setUser(data.user)
      return { success: true, message: data.message }
    } catch (error: any) {
      const message = error.response?.data?.error || '登录失败'
      return { success: false, message }
    } finally {
      isLoading.value = false
    }
  }

  async function register(form: RegisterForm) {
    isLoading.value = true
    try {
      const response = await authApi.register(form)
      const data = response.data as any
      setToken(data.access_token)
      setUser(data.user)
      return { success: true, message: data.message }
    } catch (error: any) {
      const message = error.response?.data?.error || '注册失败'
      return { success: false, message }
    } finally {
      isLoading.value = false
    }
  }

  async function fetchProfile() {
    if (!token.value) return false
    try {
      const response = await authApi.getProfile()
      setUser(response.data)
      return true
    } catch {
      logout()
      return false
    }
  }

  async function updateProfile(data: Partial<User>) {
    try {
      const response = await authApi.updateProfile(data)
      setUser(response.data)
      return { success: true, message: '更新成功' }
    } catch (error: any) {
      const message = error.response?.data?.error || '更新失败'
      return { success: false, message }
    }
  }

  function logout() {
    setToken(null)
    setUser(null)
  }

  function initializeFromStorage() {
    const storedUser = localStorage.getItem('user')
    if (storedUser) {
      try {
        user.value = JSON.parse(storedUser)
      } catch {
        user.value = null
      }
    }
  }

  return {
    user,
    token,
    isLoading,
    isLoggedIn,
    login,
    register,
    fetchProfile,
    updateProfile,
    logout,
    initializeFromStorage
  }
})
