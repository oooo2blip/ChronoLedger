<template>
  <div class="projects-page">
    <div class="page-header">
      <h2 class="page-title">项目管理</h2>
      <button class="btn btn-primary" @click="showCreateModal = true">
        + 新建项目
      </button>
    </div>
    
    <div v-if="loading" class="loading-center">
      <div class="spinner"></div>
    </div>
    
    <div v-else-if="projects.length === 0" class="empty-state">
      <div class="empty-state-icon">📁</div>
      <h3>暂无项目</h3>
      <p>创建一个新项目开始记录工时</p>
      <button class="btn btn-primary mt-4" @click="showCreateModal = true">
        创建第一个项目
      </button>
    </div>
    
    <div v-else class="projects-grid">
      <div 
        v-for="project in projects" 
        :key="project.id"
        class="project-card"
        @click="goToProject(project.id)"
      >
        <div class="project-header">
          <div 
            class="project-color"
            :style="{ backgroundColor: project.color }"
          ></div>
          <h3 class="project-name">{{ project.name }}</h3>
          <div class="project-actions" @click.stop>
            <button class="btn btn-sm btn-secondary" @click="editProject(project)">
              编辑
            </button>
            <button class="btn btn-sm btn-danger" @click="deleteProject(project)">
              删除
            </button>
          </div>
        </div>
        <p v-if="project.description" class="project-desc">
          {{ project.description }}
        </p>
        <p v-else class="project-desc text-muted">
          暂无描述
        </p>
        <div class="project-footer">
          <span class="text-muted text-sm">点击查看任务详情</span>
        </div>
      </div>
    </div>
    
    <div v-if="showCreateModal || showEditModal" class="modal-overlay" @click.self="closeModals">
      <div class="modal">
        <div class="modal-header">
          <h3 class="modal-title">
            {{ showEditModal ? '编辑项目' : '新建项目' }}
          </h3>
          <button class="modal-close" @click="closeModals">&times;</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label class="form-label">项目名称</label>
            <input 
              v-model="projectForm.name" 
              type="text" 
              class="form-input"
              placeholder="请输入项目名称"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">项目颜色</label>
            <div class="color-picker">
              <button 
                v-for="color in colorOptions" 
                :key="color"
                class="color-option"
                :class="{ active: projectForm.color === color }"
                :style="{ backgroundColor: color }"
                @click="projectForm.color = color"
              ></button>
            </div>
          </div>
          
          <div class="form-group">
            <label class="form-label">项目描述</label>
            <textarea 
              v-model="projectForm.description" 
              class="form-textarea"
              placeholder="请输入项目描述（可选）"
            ></textarea>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-secondary" @click="closeModals">取消</button>
          <button class="btn btn-primary" @click="saveProject" :disabled="!projectForm.name">
            保存
          </button>
        </div>
      </div>
    </div>
    
    <div v-if="showDeleteModal" class="modal-overlay" @click.self="showDeleteModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3 class="modal-title">确认删除</h3>
          <button class="modal-close" @click="showDeleteModal = false">&times;</button>
        </div>
        <div class="modal-body">
          <p>确定要删除项目「{{ deletingProject?.name }}」吗？</p>
          <p class="text-muted mt-2">此操作将删除该项目下的所有任务，且无法恢复。</p>
        </div>
        <div class="modal-footer">
          <button class="btn btn-secondary" @click="showDeleteModal = false">取消</button>
          <button class="btn btn-danger" @click="confirmDelete">确认删除</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { projectApi } from '@/api'
import type { Project } from '@/types'

const router = useRouter()

const projects = ref<Project[]>([])
const loading = ref(true)
const showCreateModal = ref(false)
const showEditModal = ref(false)
const showDeleteModal = ref(false)
const deletingProject = ref<Project | null>(null)
const editingId = ref<number | null>(null)

const colorOptions = [
  '#3b82f6', '#ef4444', '#22c55e', '#f59e0b', 
  '#8b5cf6', '#ec4899', '#06b6d4', '#6b7280'
]

const projectForm = reactive({
  name: '',
  color: colorOptions[0],
  description: ''
})

const loadProjects = async () => {
  loading.value = true
  try {
    const response = await projectApi.getAll()
    projects.value = response.data
  } catch (error) {
    console.error('加载项目失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadProjects()
})

const goToProject = (id: number) => {
  router.push(`/projects/${id}`)
}

const editProject = (project: Project) => {
  editingId.value = project.id
  projectForm.name = project.name
  projectForm.color = project.color
  projectForm.description = project.description
  showEditModal.value = true
}

const deleteProject = (project: Project) => {
  deletingProject.value = project
  showDeleteModal.value = true
}

const closeModals = () => {
  showCreateModal.value = false
  showEditModal.value = false
  editingId.value = null
  resetForm()
}

const resetForm = () => {
  projectForm.name = ''
  projectForm.color = colorOptions[0]
  projectForm.description = ''
}

const saveProject = async () => {
  if (!projectForm.name) return
  
  try {
    if (showEditModal.value && editingId.value) {
      await projectApi.update(editingId.value, projectForm)
    } else {
      await projectApi.create(projectForm)
    }
    closeModals()
    loadProjects()
  } catch (error: any) {
    alert(error.response?.data?.error || '操作失败')
  }
}

const confirmDelete = async () => {
  if (!deletingProject.value) return
  
  try {
    await projectApi.delete(deletingProject.value.id)
    showDeleteModal.value = false
    deletingProject.value = null
    loadProjects()
  } catch (error: any) {
    alert(error.response?.data?.error || '删除失败')
  }
}
</script>

<style scoped>
.projects-page {
  max-width: 1200px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-title {
  font-size: 24px;
  font-weight: 700;
}

.loading-center {
  display: flex;
  justify-content: center;
  padding: 60px;
}

.projects-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
}

.project-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: var(--shadow);
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.project-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-lg);
}

.project-header {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 12px;
}

.project-color {
  width: 12px;
  height: 40px;
  border-radius: 6px;
  flex-shrink: 0;
}

.project-name {
  flex: 1;
  font-size: 18px;
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.project-actions {
  display: flex;
  gap: 8px;
  flex-shrink: 0;
}

.project-desc {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.6;
  margin-bottom: 16px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.project-footer {
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
}

.color-picker {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.color-option {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  border: 2px solid transparent;
  transition: transform 0.2s;
}

.color-option:hover {
  transform: scale(1.1);
}

.color-option.active {
  border-color: var(--text-primary);
}
</style>
