<template>
  <div class="profile-page">
    <h2 class="page-title">个人设置</h2>
    
    <div class="grid grid-cols-2">
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">基本信息</h3>
        </div>
        
        <form @submit.prevent="handleUpdate" class="profile-form">
          <div class="form-group">
            <label class="form-label">用户名</label>
            <input 
              v-model="form.username" 
              type="text" 
              class="form-input"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">邮箱</label>
            <input 
              v-model="form.email" 
              type="email" 
              class="form-input"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">新密码（不修改请留空）</label>
            <input 
              v-model="form.password" 
              type="password" 
              class="form-input"
              placeholder="留空则不修改密码"
            />
          </div>
          
          <div v-if="error" class="error-message">{{ error }}</div>
          <div v-if="success" class="success-message">{{ success }}</div>
          
          <button 
            type="submit" 
            class="btn btn-primary"
            :disabled="loading"
          >
            <span v-if="loading" class="spinner"></span>
            <span v-else>保存修改</span>
          </button>
        </form>
      </div>
      
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">账号信息</h3>
        </div>
        
        <div class="info-list">
          <div class="info-item">
            <span class="info-label">用户ID</span>
            <span class="info-value">{{ userStore.user?.id }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">注册时间</span>
            <span class="info-value">{{ formatDate(userStore.user?.created_at) }}</span>
          </div>
          <div class="info-item">
            <span class="info-label">当前状态</span>
            <span class="info-value status-active">正常</span>
          </div>
        </div>
        
        <div class="danger-zone">
          <h4 class="danger-title">危险操作</h4>
          <p class="danger-desc">退出登录将清除本地保存的登录状态</p>
          <button class="btn btn-danger" @click="handleLogout">
            退出登录
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/store/user'
import dayjs from 'dayjs'

const router = useRouter()
const userStore = useUserStore()

const form = reactive({
  username: '',
  email: '',
  password: ''
})

const loading = ref(false)
const error = ref('')
const success = ref('')

onMounted(() => {
  if (userStore.user) {
    form.username = userStore.user.username
    form.email = userStore.user.email
  }
})

const formatDate = (date?: string) => {
  if (!date) return '-'
  return dayjs(date).format('YYYY-MM-DD HH:mm')
}

const handleUpdate = async () => {
  loading.value = true
  error.value = ''
  success.value = ''
  
  const result = await userStore.updateProfile({
    username: form.username,
    email: form.email,
    ...(form.password ? { password: form.password } : {})
  } as any)
  
  loading.value = false
  
  if (result.success) {
    success.value = result.message
    form.password = ''
    setTimeout(() => {
      success.value = ''
    }, 3000)
  } else {
    error.value = result.message
  }
}

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.profile-page {
  max-width: 900px;
}

.page-title {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: 24px;
}

.profile-form {
  max-width: 100%;
}

.error-message {
  background-color: rgba(239, 68, 68, 0.1);
  color: var(--danger-color);
  padding: 12px;
  border-radius: 8px;
  font-size: 14px;
  margin-bottom: 16px;
}

.success-message {
  background-color: rgba(34, 197, 94, 0.1);
  color: var(--success-color);
  padding: 12px;
  border-radius: 8px;
  font-size: 14px;
  margin-bottom: 16px;
}

.info-list {
  margin-bottom: 32px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  padding: 12px 0;
  border-bottom: 1px solid var(--border-color);
}

.info-label {
  color: var(--text-secondary);
  font-size: 14px;
}

.info-value {
  font-size: 14px;
  font-weight: 500;
}

.status-active {
  color: var(--success-color);
}

.danger-zone {
  border-top: 1px solid var(--border-color);
  padding-top: 20px;
}

.danger-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--danger-color);
  margin-bottom: 8px;
}

.danger-desc {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 16px;
}
</style>
