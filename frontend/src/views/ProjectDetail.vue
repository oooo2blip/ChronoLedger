<template>
  <div class="project-detail-page">
    <div class="page-header">
      <div class="breadcrumb">
        <router-link to="/projects">项目管理</router-link>
        <span class="separator">/</span>
        <span class="current">{{ project?.name || '加载中...' }}</span>
      </div>
      <button class="btn btn-primary" @click="showCreateTaskModal = true">
        + 新建任务
      </button>
    </div>
    
    <div v-if="loading" class="loading-center">
      <div class="spinner"></div>
    </div>
    
    <div v-else-if="!project" class="empty-state">
      <div class="empty-state-icon">😕</div>
      <h3>项目不存在</h3>
      <p>该项目可能已被删除</p>
      <router-link to="/projects" class="btn btn-primary mt-4">
        返回项目列表
      </router-link>
    </div>
    
    <div v-else>
      <div class="project-info card">
        <div class="info-header">
          <div 
            class="project-color"
            :style="{ backgroundColor: project.color }"
          ></div>
          <div class="info-content">
            <h2 class="project-name">{{ project.name }}</h2>
            <p v-if="project.description" class="project-desc">
              {{ project.description }}
            </p>
          </div>
        </div>
      </div>
      
      <div class="tasks-section">
        <h3 class="section-title">任务列表</h3>
        
        <div v-if="tasks.length === 0" class="empty-state card">
          <div class="empty-state-icon">📋</div>
          <h3>暂无任务</h3>
          <p>创建任务后可以记录工时</p>
          <button class="btn btn-primary mt-4" @click="showCreateTaskModal = true">
            创建第一个任务
          </button>
        </div>
        
        <div v-else class="tasks-list">
          <div 
            v-for="task in tasks" 
            :key="task.id"
            class="task-card card"
          >
            <div class="task-header">
              <h4 class="task-name">{{ task.name }}</h4>
              <div class="task-actions">
                <button class="btn btn-sm btn-secondary" @click="editTask(task)">
                  编辑
                </button>
                <button class="btn btn-sm btn-danger" @click="deleteTask(task)">
                  删除
                </button>
              </div>
            </div>
            <p v-if="task.description" class="task-desc">
              {{ task.description }}
            </p>
            <div v-if="task.tags.length > 0" class="task-tags">
              <span v-for="tag in task.tags" :key="tag.id" class="tag">
                #{{ tag.name }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div v-if="showCreateTaskModal || showEditTaskModal" class="modal-overlay" @click.self="closeTaskModals">
      <div class="modal">
        <div class="modal-header">
          <h3 class="modal-title">
            {{ showEditTaskModal ? '编辑任务' : '新建任务' }}
          </h3>
          <button class="modal-close" @click="closeTaskModals">&times;</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label class="form-label">任务名称</label>
            <input 
              v-model="taskForm.name" 
              type="text" 
              class="form-input"
              placeholder="请输入任务名称"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">任务描述</label>
            <textarea 
              v-model="taskForm.description" 
              class="form-textarea"
              placeholder="请输入任务描述（可选）"
            ></textarea>
          </div>
          
          <div class="form-group">
            <label class="form-label">标签（用逗号分隔）</label>
            <input 
              v-model="taskForm.tagsInput" 
              type="text" 
              class="form-input"
              placeholder="例如：开发, 紧急, 重要"
            />
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-secondary" @click="closeTaskModals">取消</button>
          <button class="btn btn-primary" @click="saveTask" :disabled="!taskForm.name">
            保存
          </button>
        </div>
      </div>
    </div>
    
    <div v-if="showDeleteTaskModal" class="modal-overlay" @click.self="showDeleteTaskModal = false">
      <div class="modal">
        <div class="modal-header">
          <h3 class="modal-title">确认删除</h3>
          <button class="modal-close" @click="showDeleteTaskModal = false">&times;</button>
        </div>
        <div class="modal-body">
          <p>确定要删除任务「{{ deletingTask?.name }}」吗？</p>
          <p class="text-muted mt-2">此操作将删除该任务下的所有工时记录，且无法恢复。</p>
        </div>
        <div class="modal-footer">
          <button class="btn btn-secondary" @click="showDeleteTaskModal = false">取消</button>
          <button class="btn btn-danger" @click="confirmDeleteTask">确认删除</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { projectApi, taskApi } from '@/api'
import type { Project, Task, Tag } from '@/types'

const route = useRoute()
const projectId = computed(() => Number(route.params.id))

import { computed } from 'vue'

const project = ref<Project | null>(null)
const tasks = ref<Task[]>([])
const loading = ref(true)
const showCreateTaskModal = ref(false)
const showEditTaskModal = ref(false)
const showDeleteTaskModal = ref(false)
const deletingTask = ref<Task | null>(null)
const editingTaskId = ref<number | null>(null)

const taskForm = reactive({
  name: '',
  description: '',
  tagsInput: ''
})

const loadProject = async () => {
  loading.value = true
  try {
    const projectResponse = await projectApi.getById(projectId.value)
    project.value = projectResponse.data
    
    const tasksResponse = await taskApi.getByProject(projectId.value)
    tasks.value = tasksResponse.data
  } catch (error) {
    console.error('加载项目失败:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadProject()
})

const closeTaskModals = () => {
  showCreateTaskModal.value = false
  showEditTaskModal.value = false
  editingTaskId.value = null
  resetTaskForm()
}

const resetTaskForm = () => {
  taskForm.name = ''
  taskForm.description = ''
  taskForm.tagsInput = ''
}

const editTask = (task: Task) => {
  editingTaskId.value = task.id
  taskForm.name = task.name
  taskForm.description = task.description
  taskForm.tagsInput = task.tags.map(t => t.name).join(', ')
  showEditTaskModal.value = true
}

const deleteTask = (task: Task) => {
  deletingTask.value = task
  showDeleteTaskModal.value = true
}

const saveTask = async () => {
  if (!taskForm.name || !project.value) return
  
  const tags = taskForm.tagsInput
    .split(',')
    .map(t => t.trim())
    .filter(t => t.length > 0)
  
  try {
    if (showEditTaskModal.value && editingTaskId.value) {
      await taskApi.update(editingTaskId.value, {
        name: taskForm.name,
        description: taskForm.description,
        tags
      } as any)
    } else {
      await taskApi.create(project.value.id, {
        name: taskForm.name,
        description: taskForm.description,
        tags
      } as any)
    }
    closeTaskModals()
    loadProject()
  } catch (error: any) {
    alert(error.response?.data?.error || '操作失败')
  }
}

const confirmDeleteTask = async () => {
  if (!deletingTask.value) return
  
  try {
    await taskApi.delete(deletingTask.value.id)
    showDeleteTaskModal.value = false
    deletingTask.value = null
    loadProject()
  } catch (error: any) {
    alert(error.response?.data?.error || '删除失败')
  }
}
</script>

<style scoped>
.project-detail-page {
  max-width: 900px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.breadcrumb {
  font-size: 14px;
}

.separator {
  color: var(--text-secondary);
  margin: 0 8px;
}

.current {
  color: var(--text-primary);
  font-weight: 500;
}

.loading-center {
  display: flex;
  justify-content: center;
  padding: 60px;
}

.project-info {
  margin-bottom: 24px;
}

.info-header {
  display: flex;
  gap: 16px;
}

.project-color {
  width: 16px;
  border-radius: 8px;
  flex-shrink: 0;
}

.project-name {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: 8px;
}

.project-desc {
  color: var(--text-secondary);
  line-height: 1.6;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 16px;
}

.tasks-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.task-card {
  padding: 20px;
}

.task-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.task-name {
  font-size: 16px;
  font-weight: 600;
}

.task-actions {
  display: flex;
  gap: 8px;
}

.task-desc {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.task-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
</style>
