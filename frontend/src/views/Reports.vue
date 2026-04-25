<template>
  <div class="reports-page">
    <div class="page-header">
      <h2 class="page-title">周报 / 月报</h2>
    </div>
    
    <div class="card">
      <div class="report-config">
        <div class="config-group">
          <label class="form-label">报告类型</label>
          <div class="type-buttons">
            <button 
              class="type-btn"
              :class="{ active: reportType === 'weekly' }"
              @click="reportType = 'weekly'"
            >
              周报
            </button>
            <button 
              class="type-btn"
              :class="{ active: reportType === 'monthly' }"
              @click="reportType = 'monthly'"
            >
              月报
            </button>
          </div>
        </div>
        
        <div class="config-group">
          <label class="form-label">日期范围</label>
          <div class="date-inputs">
            <input 
              v-model="startDate" 
              type="date" 
              class="form-input"
            />
            <span class="date-separator">至</span>
            <input 
              v-model="endDate" 
              type="date" 
              class="form-input"
            />
          </div>
        </div>
        
        <div class="config-group">
          <label class="form-label">快捷选择</label>
          <div class="quick-buttons">
            <button class="quick-btn" @click="selectThisWeek">本周</button>
            <button class="quick-btn" @click="selectLastWeek">上周</button>
            <button class="quick-btn" @click="selectThisMonth">本月</button>
            <button class="quick-btn" @click="selectLastMonth">上月</button>
          </div>
        </div>
        
        <button 
          class="btn btn-primary generate-btn"
          @click="generateReport"
          :disabled="loading"
        >
          {{ loading ? '生成中...' : '生成报告' }}
        </button>
      </div>
    </div>
    
    <div v-if="report" class="report-content">
      <div class="card report-header">
        <h3 class="report-title">
          {{ formatDate(startDate) }} - {{ formatDate(endDate) }} 工时报告
        </h3>
        <div class="report-summary">
          <div class="summary-item">
            <div class="summary-value">{{ report.total_hours }}</div>
            <div class="summary-label">总工时（小时）</div>
          </div>
          <div class="summary-item">
            <div class="summary-value">{{ report.entry_count }}</div>
            <div class="summary-label">记录条数</div>
          </div>
          <div class="summary-item">
            <div class="summary-value">{{ (report.total_hours / Math.max(1, report.daily_summary.length)).toFixed(1) }}</div>
            <div class="summary-label">日均工时</div>
          </div>
        </div>
      </div>
      
      <div class="grid grid-cols-2">
        <div class="card">
          <div class="card-header">
            <h3 class="card-title">项目工时分布</h3>
          </div>
          <div v-if="report.projects.length === 0" class="empty-state">
            <p class="text-muted">暂无数据</p>
          </div>
          <div v-else class="project-list">
            <div 
              v-for="project in sortedProjects" 
              :key="project.id"
              class="project-item"
            >
              <div class="project-header">
                <div class="project-info">
                  <div 
                    class="project-color"
                    :style="{ backgroundColor: project.color }"
                  ></div>
                  <span class="project-name">{{ project.name }}</span>
                </div>
                <span class="project-hours">{{ project.hours }}h</span>
              </div>
              
              <div class="project-bar">
                <div 
                  class="bar-fill"
                  :style="{ 
                    width: getProjectPercentage(project.hours) + '%',
                    backgroundColor: project.color
                  }"
                ></div>
              </div>
              
              <div class="project-tasks" v-if="project.tasks.length > 0">
                <div 
                  v-for="task in project.tasks" 
                  :key="task.id"
                  class="task-item"
                >
                  <span class="task-name">{{ task.name }}</span>
                  <span class="task-hours">{{ task.hours }}h</span>
                </div>
              </div>
            </div>
          </div>
        </div>
        
        <div class="card">
          <div class="card-header">
            <h3 class="card-title">每日工时</h3>
          </div>
          <div v-if="report.daily_summary.length === 0" class="empty-state">
            <p class="text-muted">暂无数据</p>
          </div>
          <div v-else ref="dailyChartRef" class="chart-container"></div>
        </div>
      </div>
      
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">每日明细</h3>
        </div>
        <div class="daily-table">
          <table>
            <thead>
              <tr>
                <th>日期</th>
                <th>工时（小时）</th>
                <th>记录数</th>
                <th>状态</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="day in report.daily_summary" :key="day.date">
                <td>{{ formatDate(day.date) }}</td>
                <td class="hours-cell">{{ day.hours }}</td>
                <td>{{ day.entry_count }}</td>
                <td>
                  <span 
                    class="status-badge"
                    :class="getDayStatus(day.hours)"
                  >
                    {{ getDayStatusText(day.hours) }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch, onUnmounted } from 'vue'
import { statsApi } from '@/api'
import type { Report } from '@/types'
import * as echarts from 'echarts'
import dayjs from 'dayjs'

const loading = ref(false)
const reportType = ref<'weekly' | 'monthly'>('weekly')
const startDate = ref('')
const endDate = ref('')
const report = ref<Report | null>(null)

const dailyChartRef = ref<HTMLElement | null>(null)
let dailyChart: echarts.ECharts | null = null

const sortedProjects = computed(() => {
  if (!report.value) return []
  return [...report.value.projects].sort((a, b) => b.hours - a.hours)
})

const totalHours = computed(() => {
  return report.value?.total_hours || 0
})

const getProjectPercentage = (hours: number) => {
  if (totalHours.value === 0) return 0
  return (hours / totalHours.value) * 100
}

const formatDate = (dateStr: string) => {
  return dayjs(dateStr).format('YYYY年MM月DD日')
}

const getDayStatus = (hours: number) => {
  if (hours >= 8) return 'good'
  if (hours >= 4) return 'normal'
  return 'low'
}

const getDayStatusText = (hours: number) => {
  if (hours >= 8) return '满勤'
  if (hours >= 4) return '正常'
  return '偏少'
}

const selectThisWeek = () => {
  const today = dayjs()
  startDate.value = today.startOf('week').format('YYYY-MM-DD')
  endDate.value = today.format('YYYY-MM-DD')
}

const selectLastWeek = () => {
  const today = dayjs()
  const lastWeek = today.subtract(1, 'week')
  startDate.value = lastWeek.startOf('week').format('YYYY-MM-DD')
  endDate.value = lastWeek.endOf('week').format('YYYY-MM-DD')
}

const selectThisMonth = () => {
  const today = dayjs()
  startDate.value = today.startOf('month').format('YYYY-MM-DD')
  endDate.value = today.format('YYYY-MM-DD')
}

const selectLastMonth = () => {
  const today = dayjs()
  const lastMonth = today.subtract(1, 'month')
  startDate.value = lastMonth.startOf('month').format('YYYY-MM-DD')
  endDate.value = lastMonth.endOf('month').format('YYYY-MM-DD')
}

const generateReport = async () => {
  if (!startDate.value || !endDate.value) {
    alert('请选择日期范围')
    return
  }
  
  loading.value = true
  try {
    const response = await statsApi.getReport({
      start_date: startDate.value,
      end_date: endDate.value,
      type: reportType.value
    })
    report.value = response.data
    nextTick(() => {
      initDailyChart()
    })
  } catch (error) {
    console.error('生成报告失败:', error)
  } finally {
    loading.value = false
  }
}

import { nextTick } from 'vue'

const initDailyChart = () => {
  if (!dailyChartRef.value || !report.value) return
  
  if (dailyChart) {
    dailyChart.dispose()
  }
  
  dailyChart = echarts.init(dailyChartRef.value)
  
  const dates = report.value.daily_summary.map(d => {
    const date = dayjs(d.date)
    return `${date.month() + 1}/${date.date()}`
  })
  const hours = report.value.daily_summary.map(d => d.hours)
  
  const option = {
    tooltip: {
      trigger: 'axis',
      formatter: '{b}<br/>工时: {c}小时'
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: dates,
      axisLine: {
        lineStyle: { color: '#e2e8f0' }
      },
      axisLabel: {
        color: '#64748b',
        rotate: dates.length > 7 ? 45 : 0
      }
    },
    yAxis: {
      type: 'value',
      name: '小时',
      axisLine: {
        show: false
      },
      splitLine: {
        lineStyle: { color: '#e2e8f0' }
      },
      axisLabel: {
        color: '#64748b'
      }
    },
    series: [
      {
        data: hours,
        type: 'bar',
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#3b82f6' },
            { offset: 1, color: '#667eea' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      }
    ]
  }
  
  dailyChart.setOption(option)
}

const handleResize = () => {
  if (dailyChart) {
    dailyChart.resize()
  }
}

watch(reportType, () => {
  if (reportType.value === 'weekly') {
    selectThisWeek()
  } else {
    selectThisMonth()
  }
})

onMounted(() => {
  selectThisWeek()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (dailyChart) {
    dailyChart.dispose()
  }
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.reports-page {
  max-width: 1200px;
}

.page-title {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: 24px;
}

.report-config {
  display: flex;
  flex-wrap: wrap;
  gap: 24px;
  align-items: flex-end;
}

.config-group {
  flex: 1;
  min-width: 200px;
}

.form-label {
  display: block;
  margin-bottom: 8px;
  font-size: 14px;
  font-weight: 500;
}

.type-buttons,
.quick-buttons {
  display: flex;
  gap: 8px;
}

.type-btn,
.quick-btn {
  padding: 10px 20px;
  background-color: white;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
  transition: all 0.2s;
}

.type-btn:hover,
.quick-btn:hover {
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.type-btn.active {
  background-color: var(--primary-color);
  border-color: var(--primary-color);
  color: white;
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
  font-size: 14px;
  color: var(--text-secondary);
}

.generate-btn {
  min-width: 120px;
}

.report-content {
  margin-top: 24px;
}

.report-header {
  text-align: center;
  padding: 32px;
}

.report-title {
  font-size: 20px;
  font-weight: 700;
  margin-bottom: 24px;
}

.report-summary {
  display: flex;
  justify-content: center;
  gap: 48px;
}

.summary-item {
  text-align: center;
}

.summary-value {
  font-size: 36px;
  font-weight: 700;
  color: var(--primary-color);
  line-height: 1;
}

.summary-label {
  font-size: 14px;
  color: var(--text-secondary);
  margin-top: 8px;
}

.project-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.project-item {
  padding: 16px;
  background-color: var(--bg-color);
  border-radius: 12px;
}

.project-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.project-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.project-color {
  width: 8px;
  height: 28px;
  border-radius: 4px;
}

.project-name {
  font-size: 15px;
  font-weight: 600;
}

.project-hours {
  font-size: 18px;
  font-weight: 700;
  color: var(--primary-color);
}

.project-bar {
  height: 8px;
  background-color: white;
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 12px;
}

.bar-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.3s ease;
}

.project-tasks {
  padding: 12px;
  background-color: white;
  border-radius: 8px;
}

.task-item {
  display: flex;
  justify-content: space-between;
  padding: 6px 0;
  font-size: 13px;
}

.task-item:not(:last-child) {
  border-bottom: 1px dashed var(--border-color);
}

.task-name {
  color: var(--text-secondary);
}

.task-hours {
  font-weight: 500;
  color: var(--text-primary);
}

.chart-container {
  height: 280px;
  width: 100%;
}

.daily-table table {
  width: 100%;
  border-collapse: collapse;
}

.daily-table th,
.daily-table td {
  padding: 14px 16px;
  text-align: left;
  border-bottom: 1px solid var(--border-color);
}

.daily-table th {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  background-color: var(--bg-color);
}

.daily-table tr:last-child td {
  border-bottom: none;
}

.hours-cell {
  font-weight: 600;
  color: var(--primary-color);
}

.status-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
}

.status-badge.good {
  background-color: rgba(34, 197, 94, 0.1);
  color: #16a34a;
}

.status-badge.normal {
  background-color: rgba(59, 130, 246, 0.1);
  color: #2563eb;
}

.status-badge.low {
  background-color: rgba(245, 158, 11, 0.1);
  color: #d97706;
}

@media (max-width: 768px) {
  .report-config {
    flex-direction: column;
    align-items: stretch;
  }
  
  .grid-cols-2 {
    grid-template-columns: 1fr;
  }
  
  .report-summary {
    flex-direction: column;
    gap: 24px;
  }
  
  .daily-table {
    overflow-x: auto;
  }
}
</style>
