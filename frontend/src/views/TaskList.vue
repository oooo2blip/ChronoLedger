<template>
  <div class="task-list-page">
    <div class="page-header">
      <h2 class="page-title">任务明细</h2>
    </div>
    
    <div class="filter-card card">
      <h3 class="section-title">筛选条件</h3>
      
      <div class="filters-grid">
        <div class="filter-item">
          <label class="filter-label">项目</label>
          <select v-model="filters.projectId" class="form-select" @change="onProjectChange">
            <option value="">全部项目</option>
            <option v-for="p in projects" :key="p.id" :value="p.id">
              {{ p.name }}
            </option>
          </select>
        </div>
        
        <div class="filter-item">
          <label class="filter-label">标签</label>
          <div class="tags-filter">
            <div 
              v-for="tag in allTags" 
              :key="tag.id"
              class="tag-option"
              :class="{ active: selectedTags.includes(tag.name) }"
              @click="toggleTag(tag.name)"
            >
              #{{ tag.name }}
            </div>
            <div v-if="allTags.length === 0" class="text-muted text-sm">
              暂无标签，创建任务时可添加标签
            </div>
          </div>
        </div>
        
        <div class="filter-item">
          <label class="filter-label">排序方式</label>
          <select v-model="sortBy" class="form-select" @change="onSortChange">
            <option value="start_time_desc">时间倒序</option>
            <option value="start_time_asc">时间正序</option>
            <option value="duration_desc">时长降序</option>
            <option value="duration_asc">时长升序</option>
          </select>
        </div>
        
        <div class="filter-item date-filter">
          <label class="filter-label">日期范围</label>
          <div class="date-inputs">
            <input 
              v-model="filters.startDate" 
              type="date" 
              class="form-input"
              @change="onDateChange"
            />
            <span class="date-separator">至</span>
            <input 
              v-model="filters.endDate" 
              type="date" 
              class="form-input"
              @change="onDateChange"
            />
          </div>
        </div>
      </div>
      
      <div class="filter-actions">
        <button class="btn btn-secondary" @click="resetFilters">重置筛选</button>
        <button class="btn btn-primary" @click="loadEntries">
          <span v-if="loading" class="spinner"></span>
          <span v-else>查询</span>
        </button>
      </div>
      
      <div class="active-filters" v-if="hasActiveFilters">
        <span class="text-sm text-muted">当前筛选：</span>
        <span v-if="filters.projectId" class="active-filter-chip">
          项目: {{ getProjectName(filters.projectId) }}
          <button class="chip-close" @click="filters.projectId = ''; loadEntries()">×</button>
        </span>
        <span v-for="tag in selectedTags" :key="tag" class="active-filter-chip">
          #{{ tag }}
          <button class="chip-close" @click="toggleTag(tag)">×</button>
        </span>
        <span v-if="filters.startDate || filters.endDate" class="active-filter-chip">
          {{ filters.startDate || '不限' }} 至 {{ filters.endDate || '不限' }}
          <button class="chip-close" @click="filters.startDate = ''; filters.endDate = ''; loadEntries()">×</button>
        </span>
      </div>
    </div>
    
    <div class="stats-summary card" v-if="!loading && entries.length > 0">
      <div class="stat-item">
        <span class="stat-value">{{ entries.length }}</span>
        <span class="stat-label">记录条数</span>
      </div>
      <div class="stat-item">
        <span class="stat-value">{{ totalHours }}</span>
        <span class="stat-label">总工时（小时）</span>
      </div>
      <div class="stat-item">
        <span class="stat-value">{{ (totalHours / Math.max(1, entries.length)).toFixed(2) }}</span>
        <span class="stat-label">平均工时</span>
      </div>
    </div>
    
    <div v-if="loading" class="loading-center">
      <div class="spinner"></div>
    </div>
    
    <div v-else-if="entries.length === 0" class="empty-state card">
      <div class="empty-state-icon">📋</div>
      <h3>暂无工时记录</h3>
      <p>调整筛选条件或先记录工时</p>
      <router-link to="/time-entry" class="btn btn-primary mt-4">
        去记录工时
      </router-link>
    </div>
    
    <div v-else class="entries-list">
      <div v-for="entry in entries" :key="entry.id" class="entry-card card">
        <div class="entry-header">
          <div class="entry-main">
            <div 
              class="project-color"
              :style="{ backgroundColor: entry.project_color }"
            ></div>
            <div class="entry-info">
              <h4 class="task-name">{{ entry.task_name }}</h4>
              <div class="project-name">{{ entry.project_name }}</div>
            </div>
          </div>
          <div class="entry-duration">
            <span class="duration-hours">{{ entry.duration_hours }}h</span>
            <span class="duration-minutes">{{ formatDuration(entry.duration) }}</span>
          </div>
        </div>
        
        <div class="entry-time-row">
          <span class="entry-date">{{ formatDate(entry.start_time) }}</span>
          <span class="entry-time">
            {{ formatTime(entry.start_time) }} - {{ formatTime(entry.end_time) }}
          </span>
        </div>
        
        <div v-if="entry.notes" class="entry-notes">
          <span class="notes-label">备注：</span>
          {{ entry.notes }}
        </div>
        
        <div v-if="entry.tags.length > 0" class="entry-tags">
          <span 
            v-for="tag in entry.tags" 
            :key="tag.id" 
            class="entry-tag"
            :class="{ active: selectedTags.includes(tag.name) }"
            @click="toggleTag(tag.name)"
          >
            #{{ tag.name }}
          </span>
        </div>
        
        <div class="entry-actions">
          <button class="btn btn-sm btn-secondary" @click="editEntry(entry)">
            编辑
          </button>
          <button class="btn btn-sm btn-danger" @click="deleteEntry(entry)">
            删除
          </button>
        </div>
      </div>
    </div>
    
    <div v-if="totalEntries > 0" class="pagination card">
      <div class="pagination-info">
        共 <span class="pagination-total">{{ totalEntries }}</span> 条记录，
        第 <span class="pagination-current-page">{{ currentPage }}</span> / <span class="pagination-total-pages">{{ totalPages }}</span> 页
      </div>
      <div class="pagination-controls">
        <button 
          class="btn btn-sm btn-secondary" 
          @click="goToPage(1)"
          :disabled="currentPage === 1"
        >
          首页
        </button>
        <button 
          class="btn btn-sm btn-secondary" 
          @click="goToPage(currentPage - 1)"
          :disabled="currentPage === 1"
        >
          上一页
        </button>
        <div class="page-numbers">
          <button 
            v-for="page in visiblePages" 
            :key="page"
            class="btn btn-sm"
            :class="page === currentPage ? 'btn-primary' : 'btn-secondary'"
            @click="goToPage(page)"
          >
            {{ page }}
          </button>
        </div>
        <button 
          class="btn btn-sm btn-secondary" 
          @click="goToPage(currentPage + 1)"
          :disabled="currentPage === totalPages"
        >
          下一页
        </button>
        <button 
          class="btn btn-sm btn-secondary" 
          @click="goToPage(totalPages)"
          :disabled="currentPage === totalPages"
        >
          末页
        </button>
      </div>
    </div>
    
    <div v-if="showEditModal" class="modal-overlay" @click.self="closeEditModal">
      <div class="modal">
        <div class="modal-header">
          <h3 class="modal-title">编辑工时记录</h3>
          <button class="modal-close" @click="closeEditModal">&times;</button>
        </div>
        <div class="modal-body">
          <div class="form-row">
            <div class="form-group">
              <label class="form-label">开始时间</label>
              <input 
                v-model="editForm.startTime" 
                type="datetime-local" 
                class="form-input"
              />
            </div>
            
            <div class="form-group">
              <label class="form-label">结束时间</label>
              <input 
                v-model="editForm.endTime" 
                type="datetime-local" 
                class="form-input"
              />
            </div>
          </div>
          
          <div class="form-group">
            <label class="form-label">备注</label>
            <textarea v-model="editForm.notes" class="form-textarea"></textarea>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn btn-secondary" @click="closeEditModal">取消</button>
          <button class="btn btn-primary" @click="updateEntry" :disabled="saving">
            {{ saving ? '保存中...' : '保存' }}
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
          <p>确定要删除这条工时记录吗？</p>
          <p class="text-muted mt-2">此操作无法撤销。</p>
        </div>
        <div class="modal-footer">
          <button class="btn btn-secondary" @click="showDeleteModal = false">取消</button>
          <button class="btn btn-danger" @click="confirmDeleteEntry">确认删除</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { projectApi, tagApi, timeEntryApi } from '@/api'
import type { Project, Tag, TimeEntry } from '@/types'
import dayjs from 'dayjs'

const loading = ref(false)
const saving = ref(false)
const projects = ref<Project[]>([])
const allTags = ref<Tag[]>([])
const entries = ref<TimeEntry[]>([])

const selectedTags = ref<string[]>([])

const sortBy = ref('start_time_desc')

const PAGE_SIZE = 20
const currentPage = ref(1)
const totalEntries = ref(0)
const totalHoursFromServer = ref(0)

const filters = ref({
  projectId: '',
  startDate: '',
  endDate: ''
})

const showEditModal = ref(false)
const showDeleteModal = ref(false)
const editingEntry = ref<TimeEntry | null>(null)
const deletingEntry = ref<TimeEntry | null>(null)

const editForm = ref({
  startTime: '',
  endTime: '',
  notes: ''
})

const hasActiveFilters = computed(() => {
  return filters.value.projectId || 
         filters.value.startDate || 
         filters.value.endDate ||
         selectedTags.value.length > 0
})

const totalHours = computed(() => {
  return totalHoursFromServer.value.toFixed(2)
})

const totalPages = computed(() => {
  return Math.ceil(totalEntries.value / PAGE_SIZE) || 1
})

const visiblePages = computed(() => {
  const pages: number[] = []
  const total = totalPages.value
  const current = currentPage.value
  
  if (total <= 7) {
    for (let i = 1; i <= total; i++) {
      pages.push(i)
    }
  } else if (current <= 4) {
    for (let i = 1; i <= 5; i++) {
      pages.push(i)
    }
  } else if (current >= total - 3) {
    for (let i = total - 4; i <= total; i++) {
      pages.push(i)
    }
  } else {
    for (let i = current - 2; i <= current + 2; i++) {
      pages.push(i)
    }
  }
  
  return pages
})

const loadProjects = async () => {
  try {
    const response = await projectApi.getAll()
    projects.value = response.data
  } catch (error) {
    console.error('加载项目失败:', error)
  }
}

const loadTags = async () => {
  try {
    const response = await tagApi.getAll()
    allTags.value = response.data
  } catch (error) {
    console.error('加载标签失败:', error)
  }
}

const getSortParams = () => {
  const sortValue = sortBy.value
  if (sortValue === 'start_time_desc') {
    return { sort_by: 'start_time', sort_order: 'desc' }
  } else if (sortValue === 'start_time_asc') {
    return { sort_by: 'start_time', sort_order: 'asc' }
  } else if (sortValue === 'duration_desc') {
    return { sort_by: 'duration', sort_order: 'desc' }
  } else if (sortValue === 'duration_asc') {
    return { sort_by: 'duration', sort_order: 'asc' }
  }
  return { sort_by: 'start_time', sort_order: 'desc' }
}

const loadEntries = async () => {
  loading.value = true
  try {
    const params: any = {}
    
    if (filters.value.projectId) {
      params.project_id = Number(filters.value.projectId)
    }
    if (filters.value.startDate) {
      params.start_date = filters.value.startDate
    }
    if (filters.value.endDate) {
      params.end_date = filters.value.endDate
    }
    if (selectedTags.value.length > 0) {
      params.tags = selectedTags.value
    }
    
    const offset = (currentPage.value - 1) * PAGE_SIZE
    params.offset = offset
    params.limit = PAGE_SIZE
    
    const sortParams = getSortParams()
    params.sort_by = sortParams.sort_by
    params.sort_order = sortParams.sort_order
    
    const response = await timeEntryApi.getAll(params)
    entries.value = response.data.data
    totalEntries.value = response.data.total
    totalHoursFromServer.value = response.data.total_hours
  } catch (error) {
    console.error('加载工时记录失败:', error)
  } finally {
    loading.value = false
  }
}

const toggleTag = (tagName: string) => {
  const idx = selectedTags.value.indexOf(tagName)
  if (idx > -1) {
    selectedTags.value.splice(idx, 1)
  } else {
    selectedTags.value.push(tagName)
  }
  currentPage.value = 1
  loadEntries()
}

const onProjectChange = () => {
  currentPage.value = 1
  loadEntries()
}

const onSortChange = () => {
  currentPage.value = 1
  loadEntries()
}

const onDateChange = () => {
  // 延迟一点让用户完成输入
}

const goToPage = (page: number) => {
  if (page < 1 || page > totalPages.value) return
  currentPage.value = page
  loadEntries()
}

const resetFilters = () => {
  filters.value = {
    projectId: '',
    startDate: '',
    endDate: ''
  }
  selectedTags.value = []
  sortBy.value = 'start_time_desc'
  currentPage.value = 1
  loadEntries()
}

const getProjectName = (projectId: string) => {
  const p = projects.value.find(p => p.id === Number(projectId))
  return p?.name || '未知项目'
}

const formatDate = (dateStr: string) => {
  return dayjs(dateStr).format('YYYY年MM月DD日 dddd')
}

const formatTime = (timeStr: string) => {
  return dayjs(timeStr).format('HH:mm')
}

const formatDuration = (seconds: number) => {
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  
  if (hours > 0) {
    return `${hours}小时${minutes}分钟`
  }
  return `${minutes}分钟`
}

const editEntry = (entry: TimeEntry) => {
  editingEntry.value = entry
  editForm.value.startTime = formatDateTimeLocal(entry.start_time)
  editForm.value.endTime = formatDateTimeLocal(entry.end_time)
  editForm.value.notes = entry.notes
  showEditModal.value = true
}

const closeEditModal = () => {
  showEditModal.value = false
  editingEntry.value = null
}

const formatDateTimeLocal = (timeStr: string) => {
  return dayjs(timeStr).format('YYYY-MM-DDTHH:mm')
}

const formatDateTimeForApi = (localStr: string) => {
  return localStr.replace('T', ' ') + ':00'
}

const updateEntry = async () => {
  if (!editingEntry.value) return
  
  saving.value = true
  
  try {
    await timeEntryApi.update(editingEntry.value.id, {
      start_time: formatDateTimeForApi(editForm.value.startTime),
      end_time: formatDateTimeForApi(editForm.value.endTime),
      notes: editForm.value.notes
    })
    
    closeEditModal()
    loadEntries()
  } catch (error: any) {
    alert(error.response?.data?.error || '更新失败')
  } finally {
    saving.value = false
  }
}

const deleteEntry = (entry: TimeEntry) => {
  deletingEntry.value = entry
  showDeleteModal.value = true
}

const confirmDeleteEntry = async () => {
  if (!deletingEntry.value) return
  
  try {
    await timeEntryApi.delete(deletingEntry.value.id)
    showDeleteModal.value = false
    deletingEntry.value = null
    loadEntries()
  } catch (error: any) {
    alert(error.response?.data?.error || '删除失败')
  }
}

watch(selectedTags, () => {
  // 标签变化时自动查询
}, { deep: true })

onMounted(() => {
  loadProjects()
  loadTags()
  loadEntries()
})
</script>

<style scoped>
.task-list-page {
  max-width: 1000px;
}

.page-title {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: 24px;
}

.filters-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 20px;
  margin-bottom: 20px;
}

@media (min-width: 768px) {
  .filters-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

.filter-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.filter-label {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
}

.tags-filter {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  min-height: 32px;
}

.tag-option {
  padding: 6px 12px;
  background-color: var(--bg-color);
  border: 1px solid var(--border-color);
  border-radius: 20px;
  font-size: 13px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.2s;
}

.tag-option:hover {
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.tag-option.active {
  background-color: var(--primary-color);
  border-color: var(--primary-color);
  color: white;
}

.date-filter {
  grid-column: span 1;
}

@media (min-width: 768px) {
  .date-filter {
    grid-column: span 3;
  }
}

.date-inputs {
  display: flex;
  align-items: center;
  gap: 12px;
}

.date-inputs .form-input {
  flex: 1;
  min-width: 150px;
}

.date-separator {
  color: var(--text-secondary);
  font-size: 14px;
}

.filter-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 16px;
  border-top: 1px solid var(--border-color);
}

.active-filters {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px dashed var(--border-color);
}

.active-filter-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  background-color: rgba(59, 130, 246, 0.1);
  color: var(--primary-color);
  border-radius: 4px;
  font-size: 13px;
}

.chip-close {
  background: none;
  border: none;
  padding: 0;
  font-size: 14px;
  cursor: pointer;
  opacity: 0.6;
}

.chip-close:hover {
  opacity: 1;
}

.stats-summary {
  display: flex;
  gap: 32px;
  padding: 20px;
  margin-bottom: 24px;
}

.stat-item {
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 28px;
  font-weight: 700;
  color: var(--primary-color);
}

.stat-label {
  font-size: 13px;
  color: var(--text-secondary);
  margin-top: 4px;
}

.loading-center {
  display: flex;
  justify-content: center;
  padding: 60px;
}

.entries-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.entry-card {
  padding: 20px;
}

.entry-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.entry-main {
  display: flex;
  gap: 12px;
}

.project-color {
  width: 6px;
  border-radius: 3px;
  flex-shrink: 0;
}

.entry-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.task-name {
  font-size: 16px;
  font-weight: 600;
}

.project-name {
  font-size: 13px;
  color: var(--text-secondary);
}

.entry-duration {
  text-align: right;
}

.duration-hours {
  display: block;
  font-size: 20px;
  font-weight: 700;
  color: var(--primary-color);
}

.duration-minutes {
  font-size: 12px;
  color: var(--text-secondary);
}

.entry-time-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding: 8px 0;
  border-bottom: 1px solid var(--border-color);
}

.entry-date {
  font-size: 14px;
  font-weight: 500;
}

.entry-time {
  font-size: 14px;
  color: var(--text-secondary);
}

.entry-notes {
  padding: 10px 12px;
  background-color: var(--bg-color);
  border-radius: 6px;
  font-size: 14px;
  margin-bottom: 12px;
}

.notes-label {
  color: var(--text-secondary);
  font-weight: 500;
}

.entry-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 12px;
}

.entry-tag {
  padding: 3px 8px;
  background-color: rgba(139, 92, 246, 0.1);
  color: #7c3aed;
  border-radius: 4px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.entry-tag:hover {
  background-color: rgba(139, 92, 246, 0.2);
}

.entry-tag.active {
  background-color: #7c3aed;
  color: white;
}

.entry-actions {
  display: flex;
  gap: 8px;
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.pagination {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 16px 20px;
  margin-top: 20px;
}

.pagination-info {
  font-size: 14px;
  color: var(--text-secondary);
}

.pagination-total,
.pagination-current-page,
.pagination-total-pages {
  font-weight: 600;
  color: var(--text-primary);
}

.pagination-controls {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.page-numbers {
  display: flex;
  gap: 4px;
}

.page-numbers .btn {
  min-width: 36px;
  padding: 6px 10px;
}

@media (max-width: 768px) {
  .form-row {
    grid-template-columns: 1fr;
  }
  
  .date-inputs {
    flex-direction: column;
    align-items: stretch;
  }
  
  .stats-summary {
    flex-direction: column;
    gap: 16px;
  }
}
</style>
