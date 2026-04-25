<template>
  <div class="time-entry-page">
    <h2 class="page-title">工时录入</h2>
    
    <div class="tabs">
      <button 
        class="tab-btn"
        :class="{ active: activeTab === 'clock' }"
        @click="activeTab = 'clock'"
      >
        🕐 表盘视图
      </button>
      <button 
        class="tab-btn"
        :class="{ active: activeTab === 'quick' }"
        @click="activeTab = 'quick'"
      >
        ⚡ 快速录入
      </button>
      <button 
        class="tab-btn"
        :class="{ active: activeTab === 'timer' }"
        @click="activeTab = 'timer'"
      >
        ⏱️ 计时器
      </button>
    </div>
    
    <div v-show="activeTab === 'clock'" class="tab-content">
      <div class="clock-section">
        <div class="clock-container">
          <svg class="clock-face" viewBox="0 0 200 200" @click="handleClockClick">
            <circle class="clock-bg" cx="100" cy="100" r="95" />
            
            <g v-for="(segment, index) in clockSegments" :key="index">
              <path
                class="clock-segment"
                :class="{ active: isSegmentSelected(index), hasEntry: segment.hasEntry }"
                :style="getSegmentStyle(index)"
                :d="getSegmentPath(index)"
                @click="toggleSegment(index)"
              />
            </g>
            
            <circle class="clock-center" cx="100" cy="100" r="20" />
            
            <g v-for="i in 12" :key="i">
              <line
                class="clock-mark"
                :x1="100 + 75 * Math.cos((i * 30 - 90) * Math.PI / 180)"
                :y1="100 + 75 * Math.sin((i * 30 - 90) * Math.PI / 180)"
                :x2="100 + 85 * Math.cos((i * 30 - 90) * Math.PI / 180)"
                :y2="100 + 85 * Math.sin((i * 30 - 90) * Math.PI / 180)"
              />
              <text
                class="clock-number"
                :x="100 + 60 * Math.cos((i * 30 - 90) * Math.PI / 180)"
                :y="100 + 60 * Math.sin((i * 30 - 90) * Math.PI / 180)"
                text-anchor="middle"
                dominant-baseline="middle"
              >
                {{ i === 12 ? 0 : i }}
              </text>
            </g>
            
            <text class="clock-label" x="100" y="100" text-anchor="middle" dominant-baseline="middle">
              {{ selectedTimeRange || '点击选择' }}
            </text>
          </svg>
        </div>
        
        <div class="clock-info">
          <p class="info-text">💡 点击表盘上的时间段来选择工时，然后在下方填写任务信息</p>
          
          <div class="selected-time" v-if="selectedSegments.length > 0">
            <h4>已选择时间段</h4>
            <p>{{ selectedTimeRange }}</p>
            <p class="duration">共计 {{ selectedDuration }} 小时</p>
          </div>
        </div>
      </div>
      
      <div class="task-form card" v-if="selectedSegments.length > 0">
        <h3 class="form-title">填写任务信息</h3>
        
        <div class="form-group">
          <label class="form-label">选择项目</label>
          <select v-model="clockForm.projectId" class="form-select" @change="loadProjectTasks">
            <option value="">-- 请选择项目 --</option>
            <option v-for="p in projects" :key="p.id" :value="p.id">
              {{ p.name }}
            </option>
          </select>
        </div>
        
        <div class="form-group" v-if="clockForm.projectId">
          <label class="form-label">选择任务</label>
          <select v-model="clockForm.taskId" class="form-select">
            <option value="">-- 请选择任务 --</option>
            <option v-for="t in currentTasks" :key="t.id" :value="t.id">
              {{ t.name }}
            </option>
          </select>
        </div>
        
        <div class="form-group">
          <label class="form-label">备注</label>
          <textarea v-model="clockForm.notes" class="form-textarea" placeholder="可选，填写工作内容备注"></textarea>
        </div>
        
        <button 
          class="btn btn-primary w-full"
          @click="saveClockEntry"
          :disabled="!clockForm.taskId || saving"
        >
          {{ saving ? '保存中...' : '保存工时记录' }}
        </button>
      </div>
    </div>
    
    <div v-show="activeTab === 'quick'" class="tab-content">
      <div class="card">
        <h3 class="form-title">快速录入工时</h3>
        
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">开始时间</label>
            <input 
              v-model="quickForm.startTime" 
              type="datetime-local" 
              class="form-input"
            />
          </div>
          
          <div class="form-group">
            <label class="form-label">结束时间</label>
            <input 
              v-model="quickForm.endTime" 
              type="datetime-local" 
              class="form-input"
            />
          </div>
        </div>
        
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">项目</label>
            <select v-model="quickForm.projectId" class="form-select" @change="loadQuickProjectTasks">
              <option value="">-- 请选择项目 --</option>
              <option v-for="p in projects" :key="p.id" :value="p.id">
                {{ p.name }}
              </option>
            </select>
          </div>
          
          <div class="form-group">
            <label class="form-label">任务</label>
            <select v-model="quickForm.taskId" class="form-select" :disabled="!quickForm.projectId">
              <option value="">-- 请选择任务 --</option>
              <option v-for="t in quickTasks" :key="t.id" :value="t.id">
                {{ t.name }}
              </option>
            </select>
          </div>
        </div>
        
        <div class="form-group">
          <label class="form-label">备注</label>
          <textarea v-model="quickForm.notes" class="form-textarea" placeholder="可选，填写工作内容备注"></textarea>
        </div>
        
        <div class="duration-preview" v-if="quickForm.startTime && quickForm.endTime">
          <span class="text-muted">预计工时：</span>
          <strong class="duration-text">{{ quickDuration }}</strong>
        </div>
        
        <button 
          class="btn btn-primary w-full mt-4"
          @click="saveQuickEntry"
          :disabled="!quickForm.taskId || !quickForm.startTime || !quickForm.endTime || saving"
        >
          {{ saving ? '保存中...' : '保存工时记录' }}
        </button>
      </div>
    </div>
    
    <div v-show="activeTab === 'timer'" class="tab-content">
      <div class="timer-section card">
        <div class="timer-display">
          <div class="timer-time">{{ timerDisplay }}</div>
          <div class="timer-status" :class="{ running: isTimerRunning }">
            {{ isTimerRunning ? '计时中...' : '已停止' }}
          </div>
        </div>
        
        <div class="timer-controls">
          <button 
            v-if="!isTimerRunning"
            class="btn btn-lg btn-primary timer-btn"
            @click="startTimer"
          >
            ▶ 开始计时
          </button>
          <button 
            v-else
            class="btn btn-lg btn-danger timer-btn"
            @click="stopTimer"
          >
            ⏹ 停止计时
          </button>
        </div>
        
        <div v-if="timerStart && timerEnd" class="timer-info">
          <div class="info-row">
            <span class="text-muted">开始时间：</span>
            <span>{{ formatDateTime(timerStart) }}</span>
          </div>
          <div class="info-row">
            <span class="text-muted">结束时间：</span>
            <span>{{ formatDateTime(timerEnd) }}</span>
          </div>
          <div class="info-row">
            <span class="text-muted">总时长：</span>
            <strong class="duration-text">{{ timerDuration }}</strong>
          </div>
        </div>
      </div>
      
      <div class="card" v-if="timerStart && timerEnd">
        <h3 class="form-title">保存计时记录</h3>
        
        <div class="form-group">
          <label class="form-label">项目</label>
          <select v-model="timerForm.projectId" class="form-select" @change="loadTimerProjectTasks">
            <option value="">-- 请选择项目 --</option>
            <option v-for="p in projects" :key="p.id" :value="p.id">
              {{ p.name }}
            </option>
          </select>
        </div>
        
        <div class="form-group">
          <label class="form-label">任务</label>
          <select v-model="timerForm.taskId" class="form-select" :disabled="!timerForm.projectId">
            <option value="">-- 请选择任务 --</option>
            <option v-for="t in timerTasks" :key="t.id" :value="t.id">
              {{ t.name }}
            </option>
          </select>
        </div>
        
        <div class="form-group">
          <label class="form-label">备注</label>
          <textarea v-model="timerForm.notes" class="form-textarea" placeholder="可选，填写工作内容备注"></textarea>
        </div>
        
        <button 
          class="btn btn-primary w-full"
          @click="saveTimerEntry"
          :disabled="!timerForm.taskId || saving"
        >
          {{ saving ? '保存中...' : '保存计时记录' }}
        </button>
      </div>
    </div>
    
    <div class="history-section">
      <div class="history-header">
        <h3 class="section-title">{{ historyTitle }}</h3>
        <button 
          class="btn btn-sm btn-toggle" 
          @click="showFilter = !showFilter"
          :class="{ expanded: showFilter }"
        >
          {{ showFilter ? '收起筛选' : '展开筛选' }}
          <span class="toggle-icon">{{ showFilter ? '▲' : '▼' }}</span>
        </button>
      </div>
      
      <div v-if="showFilter" class="filter-card card">
        <div class="filters-grid compact">
          <div class="filter-item">
            <label class="filter-label">项目</label>
            <select v-model="historyFilters.projectId" class="form-select" @change="loadEntries">
              <option value="">全部项目</option>
              <option v-for="p in projects" :key="p.id" :value="p.id">
                {{ p.name }}
              </option>
            </select>
          </div>
          
          <div class="filter-item">
            <label class="filter-label">标签</label>
            <div class="tags-filter compact">
              <div 
                v-for="tag in allTags" 
                :key="tag.id"
                class="tag-option small"
                :class="{ active: selectedHistoryTags.includes(tag.name) }"
                @click="toggleHistoryTag(tag.name)"
              >
                #{{ tag.name }}
              </div>
              <div v-if="allTags.length === 0" class="text-muted text-sm">
                暂无标签
              </div>
            </div>
          </div>
          
          <div class="filter-item date-filter">
            <label class="filter-label">日期范围</label>
            <div class="date-inputs compact">
              <input 
                v-model="historyFilters.startDate" 
                type="date" 
                class="form-input"
                @change="loadEntries"
              />
              <span class="date-separator">至</span>
              <input 
                v-model="historyFilters.endDate" 
                type="date" 
                class="form-input"
                @change="loadEntries"
              />
            </div>
          </div>
        </div>
        
        <div class="filter-actions compact">
          <button class="btn btn-sm btn-secondary" @click="resetHistoryFilters">重置</button>
          <button class="btn btn-sm btn-secondary" @click="setTodayFilter">今天</button>
          <button class="btn btn-sm btn-secondary" @click="setThisWeekFilter">本周</button>
          <button class="btn btn-sm btn-secondary" @click="setThisMonthFilter">本月</button>
        </div>
      </div>
      
      <div v-if="historyEntries.length === 0" class="empty-state card">
        <div class="empty-state-icon">📝</div>
        <h3>暂无记录</h3>
        <p>使用上方任意方式开始记录工时</p>
      </div>
      
      <div v-else class="entries-list">
        <div v-for="entry in historyEntries" :key="entry.id" class="entry-card card">
          <div class="entry-header">
            <div class="entry-project" :style="{ borderLeftColor: entry.project_color }">
              <span class="project-name">{{ entry.project_name }}</span>
              <span class="task-name">{{ entry.task_name }}</span>
            </div>
            <div class="entry-duration">
              {{ formatDuration(entry.duration) }}
            </div>
          </div>
          
          <div class="entry-time">
            <span class="text-muted">
              {{ formatTime(entry.start_time) }} - {{ formatTime(entry.end_time) }}
            </span>
          </div>
          
          <div v-if="entry.notes" class="entry-notes">
            {{ entry.notes }}
          </div>
          
          <div v-if="entry.tags.length > 0" class="entry-tags">
            <span v-for="tag in entry.tags" :key="tag.id" class="tag">
              #{{ tag.name }}
            </span>
          </div>
          
          <div class="entry-actions">
            <button class="btn btn-sm btn-secondary" @click="editEntry(entry)">编辑</button>
            <button class="btn btn-sm btn-danger" @click="deleteEntry(entry)">删除</button>
          </div>
        </div>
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
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { projectApi, taskApi, timeEntryApi, tagApi } from '@/api'
import type { Project, Task, TimeEntry, Tag } from '@/types'
import dayjs from 'dayjs'

const activeTab = ref('clock')
const projects = ref<Project[]>([])
const allTags = ref<Tag[]>([])
const historyEntries = ref<TimeEntry[]>([])
const saving = ref(false)

const showFilter = ref(false)
const selectedHistoryTags = ref<string[]>([])

const historyFilters = ref({
  projectId: '',
  startDate: '',
  endDate: ''
})

const historyTitle = computed(() => {
  const start = historyFilters.value.startDate
  const end = historyFilters.value.endDate
  const today = dayjs().format('YYYY-MM-DD')
  
  if (!start && !end) {
    return '今日工时记录'
  }
  
  if (start === today && end === today) {
    return '今日工时记录'
  }
  
  if (start && end) {
    return `${start} 至 ${end} 工时记录`
  }
  
  if (start) {
    return `${start} 起工时记录`
  }
  
  return `至 ${end} 工时记录`
})

const showEditModal = ref(false)
const showDeleteModal = ref(false)
const editingEntry = ref<TimeEntry | null>(null)
const deletingEntry = ref<TimeEntry | null>(null)

const editForm = reactive({
  startTime: '',
  endTime: '',
  notes: ''
})

const selectedSegments = ref<number[]>([])
const clockSegments = ref<{ hour: number; hasEntry: boolean }[]>([])

const clockForm = reactive({
  projectId: '',
  taskId: '',
  notes: ''
})

const currentTasks = ref<Task[]>([])

const quickForm = reactive({
  startTime: '',
  endTime: '',
  projectId: '',
  taskId: '',
  notes: ''
})

const quickTasks = ref<Task[]>([])

const isTimerRunning = ref(false)
const timerStart = ref<Date | null>(null)
const timerEnd = ref<Date | null>(null)
const timerSeconds = ref(0)
let timerInterval: number | null = null

const timerForm = reactive({
  projectId: '',
  taskId: '',
  notes: ''
})

const timerTasks = ref<Task[]>([])

const timerDisplay = computed(() => {
  const hours = Math.floor(timerSeconds.value / 3600)
  const minutes = Math.floor((timerSeconds.value % 3600) / 60)
  const seconds = timerSeconds.value % 60
  return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`
})

const timerDuration = computed(() => {
  if (!timerStart.value || !timerEnd.value) return '0小时0分钟'
  const diff = Math.floor((timerEnd.value.getTime() - timerStart.value.getTime()) / 1000)
  return formatDuration(diff)
})

const selectedTimeRange = computed(() => {
  if (selectedSegments.value.length === 0) return ''
  const sorted = [...selectedSegments.value].sort((a, b) => a - b)
  const startHour = sorted[0]
  const endHour = sorted[sorted.length - 1] + 1
  return `${startHour.toString().padStart(2, '0')}:00 - ${endHour.toString().padStart(2, '0')}:00`
})

const selectedDuration = computed(() => {
  return selectedSegments.value.length
})

const quickDuration = computed(() => {
  if (!quickForm.startTime || !quickForm.endTime) return '0小时0分钟'
  const start = new Date(quickForm.startTime)
  const end = new Date(quickForm.endTime)
  if (end <= start) return '0小时0分钟'
  const diff = Math.floor((end.getTime() - start.getTime()) / 1000)
  return formatDuration(diff)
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

const loadEntries = async (params?: {
  start_date?: string
  end_date?: string
  project_id?: number
  tags?: string[]
}) => {
  const startDate = params?.start_date || historyFilters.value.startDate
  const endDate = params?.end_date || historyFilters.value.endDate
  const projectId = params?.project_id || (historyFilters.value.projectId ? Number(historyFilters.value.projectId) : undefined)
  const tags = params?.tags || selectedHistoryTags.value
  
  try {
    const apiParams: any = {}
    
    if (startDate) {
      apiParams.start_date = startDate
    }
    if (endDate) {
      apiParams.end_date = endDate
    }
    if (projectId) {
      apiParams.project_id = projectId
    }
    if (tags && tags.length > 0) {
      apiParams.tags = tags
    }
    
    const response = await timeEntryApi.getAll(apiParams)
    historyEntries.value = response.data.data
    updateClockSegments()
  } catch (error) {
    console.error('加载记录失败:', error)
  }
}

const updateClockSegments = () => {
  const today = dayjs().format('YYYY-MM-DD')
  const todayEntries = historyEntries.value.filter(entry => {
    const entryDate = dayjs(entry.start_time).format('YYYY-MM-DD')
    return entryDate === today
  })
  
  clockSegments.value = Array.from({ length: 24 }, (_, i) => ({
    hour: i,
    hasEntry: todayEntries.some(entry => {
      const startHour = dayjs(entry.start_time).hour()
      const endHour = dayjs(entry.end_time).hour()
      return i >= startHour && i <= endHour
    })
  }))
}

const toggleHistoryTag = (tagName: string) => {
  const idx = selectedHistoryTags.value.indexOf(tagName)
  if (idx > -1) {
    selectedHistoryTags.value.splice(idx, 1)
  } else {
    selectedHistoryTags.value.push(tagName)
  }
  loadEntries()
}

const resetHistoryFilters = () => {
  historyFilters.value = {
    projectId: '',
    startDate: '',
    endDate: ''
  }
  selectedHistoryTags.value = []
  const today = dayjs().format('YYYY-MM-DD')
  historyFilters.value.startDate = today
  historyFilters.value.endDate = today
  loadEntries()
}

const setTodayFilter = () => {
  const today = dayjs().format('YYYY-MM-DD')
  historyFilters.value.startDate = today
  historyFilters.value.endDate = today
  loadEntries()
}

const setThisWeekFilter = () => {
  const today = dayjs()
  const weekStart = today.startOf('week').format('YYYY-MM-DD')
  const weekEnd = today.endOf('week').format('YYYY-MM-DD')
  historyFilters.value.startDate = weekStart
  historyFilters.value.endDate = weekEnd
  loadEntries()
}

const setThisMonthFilter = () => {
  const today = dayjs()
  const monthStart = today.startOf('month').format('YYYY-MM-DD')
  const monthEnd = today.endOf('month').format('YYYY-MM-DD')
  historyFilters.value.startDate = monthStart
  historyFilters.value.endDate = monthEnd
  loadEntries()
}

const loadProjectTasks = async () => {
  if (!clockForm.projectId) {
    currentTasks.value = []
    clockForm.taskId = ''
    return
  }
  try {
    const response = await taskApi.getByProject(Number(clockForm.projectId))
    currentTasks.value = response.data
  } catch (error) {
    console.error('加载任务失败:', error)
  }
}

const loadQuickProjectTasks = async () => {
  if (!quickForm.projectId) {
    quickTasks.value = []
    quickForm.taskId = ''
    return
  }
  try {
    const response = await taskApi.getByProject(Number(quickForm.projectId))
    quickTasks.value = response.data
  } catch (error) {
    console.error('加载任务失败:', error)
  }
}

const loadTimerProjectTasks = async () => {
  if (!timerForm.projectId) {
    timerTasks.value = []
    timerForm.taskId = ''
    return
  }
  try {
    const response = await taskApi.getByProject(Number(timerForm.projectId))
    timerTasks.value = response.data
  } catch (error) {
    console.error('加载任务失败:', error)
  }
}

const getSegmentPath = (index: number) => {
  const startAngle = (index * 15 - 90) * Math.PI / 180
  const endAngle = ((index + 1) * 15 - 90) * Math.PI / 180
  const cx = 100, cy = 100, r = 90
  const x1 = cx + r * Math.cos(startAngle)
  const y1 = cy + r * Math.sin(startAngle)
  const x2 = cx + r * Math.cos(endAngle)
  const y2 = cy + r * Math.sin(endAngle)
  return `M ${cx} ${cy} L ${x1} ${y1} A ${r} ${r} 0 0 1 ${x2} ${y2} Z`
}

const getSegmentStyle = (index: number) => {
  if (isSegmentSelected(index)) {
    return { fill: '#3b82f6', opacity: 0.7 }
  }
  if (clockSegments.value[index]?.hasEntry) {
    return { fill: '#22c55e', opacity: 0.5 }
  }
  return { fill: 'transparent' }
}

const isSegmentSelected = (index: number) => {
  return selectedSegments.value.includes(index)
}

const toggleSegment = (index: number) => {
  const idx = selectedSegments.value.indexOf(index)
  if (idx > -1) {
    selectedSegments.value.splice(idx, 1)
  } else {
    selectedSegments.value.push(index)
  }
}

const handleClockClick = () => {
  // 点击表盘任意位置触发选择，具体逻辑由 toggleSegment 处理
}

const saveClockEntry = async () => {
  if (!clockForm.taskId || selectedSegments.value.length === 0) return
  
  saving.value = true
  const sorted = [...selectedSegments.value].sort((a, b) => a - b)
  const startHour = sorted[0]
  const endHour = sorted[sorted.length - 1] + 1
  
  const today = dayjs().format('YYYY-MM-DD')
  const startTime = `${today} ${startHour.toString().padStart(2, '0')}:00:00`
  const endTime = `${today} ${endHour.toString().padStart(2, '0')}:00:00`
  
  try {
    await timeEntryApi.create({
      start_time: startTime,
      end_time: endTime,
      task_id: Number(clockForm.taskId),
      notes: clockForm.notes
    })
    
    selectedSegments.value = []
    clockForm.projectId = ''
    clockForm.taskId = ''
    clockForm.notes = ''
    currentTasks.value = []
    
    loadEntries()
  } catch (error: any) {
    alert(error.response?.data?.error || '保存失败')
  } finally {
    saving.value = false
  }
}

const saveQuickEntry = async () => {
  if (!quickForm.taskId || !quickForm.startTime || !quickForm.endTime) return
  
  saving.value = true
  
  try {
    await timeEntryApi.create({
      start_time: formatDateTimeForApi(quickForm.startTime),
      end_time: formatDateTimeForApi(quickForm.endTime),
      task_id: Number(quickForm.taskId),
      notes: quickForm.notes
    })
    
    quickForm.startTime = ''
    quickForm.endTime = ''
    quickForm.projectId = ''
    quickForm.taskId = ''
    quickForm.notes = ''
    quickTasks.value = []
    
    loadEntries()
  } catch (error: any) {
    alert(error.response?.data?.error || '保存失败')
  } finally {
    saving.value = false
  }
}

const startTimer = () => {
  timerStart.value = new Date()
  timerEnd.value = null
  timerSeconds.value = 0
  isTimerRunning.value = true
  
  timerInterval = window.setInterval(() => {
    timerSeconds.value++
  }, 1000)
}

const stopTimer = () => {
  timerEnd.value = new Date()
  isTimerRunning.value = false
  
  if (timerInterval) {
    clearInterval(timerInterval)
    timerInterval = null
  }
}

const saveTimerEntry = async () => {
  if (!timerForm.taskId || !timerStart.value || !timerEnd.value) return
  
  saving.value = true
  
  try {
    await timeEntryApi.create({
      start_time: dayjs(timerStart.value).format('YYYY-MM-DD HH:mm:ss'),
      end_time: dayjs(timerEnd.value).format('YYYY-MM-DD HH:mm:ss'),
      task_id: Number(timerForm.taskId),
      notes: timerForm.notes
    })
    
    timerForm.projectId = ''
    timerForm.taskId = ''
    timerForm.notes = ''
    timerTasks.value = []
    timerStart.value = null
    timerEnd.value = null
    timerSeconds.value = 0
    
    loadEntries()
  } catch (error: any) {
    alert(error.response?.data?.error || '保存失败')
  } finally {
    saving.value = false
  }
}

const editEntry = (entry: TimeEntry) => {
  editingEntry.value = entry
  editForm.startTime = formatDateTimeLocal(entry.start_time)
  editForm.endTime = formatDateTimeLocal(entry.end_time)
  editForm.notes = entry.notes
  showEditModal.value = true
}

const closeEditModal = () => {
  showEditModal.value = false
  editingEntry.value = null
}

const updateEntry = async () => {
  if (!editingEntry.value) return
  
  saving.value = true
  
  try {
    await timeEntryApi.update(editingEntry.value.id, {
      start_time: formatDateTimeForApi(editForm.startTime),
      end_time: formatDateTimeForApi(editForm.endTime),
      notes: editForm.notes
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

const formatDuration = (seconds: number) => {
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  
  if (hours > 0) {
    return `${hours}小时${minutes}分钟`
  }
  return `${minutes}分钟`
}

const formatTime = (timeStr: string) => {
  return dayjs(timeStr).format('HH:mm')
}

const formatDateTime = (date: Date) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm')
}

const formatDateTimeLocal = (timeStr: string) => {
  return dayjs(timeStr).format('YYYY-MM-DDTHH:mm')
}

const formatDateTimeForApi = (localStr: string) => {
  return localStr.replace('T', ' ') + ':00'
}

onMounted(() => {
  loadProjects()
  loadTags()
  
  const today = dayjs().format('YYYY-MM-DD')
  historyFilters.value.startDate = today
  historyFilters.value.endDate = today
  
  loadEntries()
  
  const now = new Date()
  const defaultStart = new Date(now.getFullYear(), now.getMonth(), now.getDate(), now.getHours() - 1)
  const defaultEnd = now
  
  quickForm.startTime = formatDateTimeLocal(dayjs(defaultStart).toISOString())
  quickForm.endTime = formatDateTimeLocal(dayjs(defaultEnd).toISOString())
})

onUnmounted(() => {
  if (timerInterval) {
    clearInterval(timerInterval)
  }
})
</script>

<style scoped>
.time-entry-page {
  max-width: 1000px;
}

.page-title {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: 24px;
}

.tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 24px;
}

.tab-btn {
  padding: 12px 24px;
  background-color: white;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
  transition: all 0.2s;
}

.tab-btn:hover {
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.tab-btn.active {
  background-color: var(--primary-color);
  border-color: var(--primary-color);
  color: white;
}

.tab-content {
  margin-bottom: 32px;
}

.clock-section {
  display: flex;
  gap: 32px;
  align-items: flex-start;
}

.clock-container {
  flex-shrink: 0;
}

.clock-face {
  width: 300px;
  height: 300px;
}

.clock-bg {
  fill: white;
  stroke: var(--border-color);
  stroke-width: 2;
}

.clock-segment {
  stroke: var(--border-color);
  stroke-width: 1;
  cursor: pointer;
  transition: opacity 0.2s;
}

.clock-segment:hover {
  opacity: 0.8;
}

.clock-segment.hasEntry {
  fill: rgba(34, 197, 94, 0.3);
}

.clock-segment.active {
  fill: var(--primary-color);
  opacity: 0.6;
}

.clock-center {
  fill: white;
}

.clock-mark {
  stroke: var(--text-secondary);
  stroke-width: 2;
}

.clock-number {
  fill: var(--text-secondary);
  font-size: 12px;
  font-weight: 500;
}

.clock-label {
  fill: var(--text-primary);
  font-size: 12px;
  font-weight: 600;
}

.clock-info {
  flex: 1;
}

.info-text {
  background-color: rgba(59, 130, 246, 0.1);
  padding: 16px;
  border-radius: 8px;
  font-size: 14px;
  color: var(--primary-color);
  margin-bottom: 24px;
}

.selected-time {
  background-color: white;
  padding: 20px;
  border-radius: 12px;
  box-shadow: var(--shadow);
}

.selected-time h4 {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.selected-time p {
  font-size: 20px;
  font-weight: 600;
}

.selected-time .duration {
  font-size: 16px;
  color: var(--primary-color);
  margin-top: 8px;
}

.form-title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.w-full {
  width: 100%;
}

.duration-preview {
  padding: 12px;
  background-color: var(--bg-color);
  border-radius: 8px;
  margin-top: 16px;
}

.duration-text {
  color: var(--primary-color);
  font-weight: 600;
}

.timer-section {
  text-align: center;
  padding: 40px;
}

.timer-display {
  margin-bottom: 32px;
}

.timer-time {
  font-size: 64px;
  font-weight: 700;
  color: var(--text-primary);
  font-family: 'SF Mono', 'Monaco', monospace;
  letter-spacing: 2px;
}

.timer-status {
  font-size: 16px;
  color: var(--text-secondary);
  margin-top: 8px;
}

.timer-status.running {
  color: var(--primary-color);
  font-weight: 500;
}

.timer-controls {
  display: flex;
  justify-content: center;
}

.timer-btn {
  min-width: 160px;
}

.timer-info {
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid var(--border-color);
  text-align: left;
}

.info-row {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 16px;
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

.entry-project {
  border-left: 4px solid;
  padding-left: 12px;
}

.project-name {
  display: block;
  font-size: 14px;
  color: var(--text-secondary);
}

.task-name {
  display: block;
  font-size: 16px;
  font-weight: 600;
  margin-top: 2px;
}

.entry-duration {
  font-size: 18px;
  font-weight: 700;
  color: var(--primary-color);
}

.entry-time {
  margin-bottom: 12px;
}

.entry-notes {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 12px;
  padding: 8px 12px;
  background-color: var(--bg-color);
  border-radius: 6px;
}

.entry-tags {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}

.entry-actions {
  display: flex;
  gap: 8px;
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.btn-toggle {
  background-color: white;
  border: 1px solid var(--border-color);
  color: var(--text-secondary);
  display: flex;
  align-items: center;
  gap: 4px;
}

.btn-toggle:hover {
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.btn-toggle.expanded {
  background-color: rgba(59, 130, 246, 0.1);
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.toggle-icon {
  font-size: 10px;
}

.filter-card {
  margin-bottom: 16px;
  padding: 16px;
}

.filters-grid.compact {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
  margin-bottom: 12px;
}

@media (min-width: 768px) {
  .filters-grid.compact {
    grid-template-columns: repeat(3, 1fr);
  }
}

.filter-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.filter-label {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
}

.tags-filter.compact {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  min-height: 28px;
}

.tag-option.small {
  padding: 4px 10px;
  font-size: 12px;
  background-color: var(--bg-color);
  border: 1px solid var(--border-color);
  border-radius: 16px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.2s;
}

.tag-option.small:hover {
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.tag-option.small.active {
  background-color: var(--primary-color);
  border-color: var(--primary-color);
  color: white;
}

.date-inputs.compact {
  display: flex;
  align-items: center;
  gap: 8px;
}

.date-inputs.compact .form-input {
  flex: 1;
  min-width: 120px;
  padding: 6px 10px;
  font-size: 13px;
}

.filter-actions.compact {
  display: flex;
  justify-content: flex-start;
  gap: 8px;
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
}
</style>
