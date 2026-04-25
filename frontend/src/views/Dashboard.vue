<template>
  <div class="dashboard-page">
    <div class="page-header">
      <h2 class="page-title">仪表盘</h2>
      <p class="page-subtitle text-muted">
        今日 {{ today }}
      </p>
    </div>
    
    <div v-if="loading" class="loading-center">
      <div class="spinner"></div>
    </div>
    
    <div v-else>
      <div class="stats-cards grid grid-cols-3">
        <div class="stat-card card">
          <div class="stat-icon" style="background-color: rgba(59, 130, 246, 0.1);">
            🌞
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.today_hours }}</div>
            <div class="stat-label">今日工时（小时）</div>
          </div>
        </div>
        
        <div class="stat-card card">
          <div class="stat-icon" style="background-color: rgba(34, 197, 94, 0.1);">
            📅
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.week_hours }}</div>
            <div class="stat-label">本周工时（小时）</div>
          </div>
        </div>
        
        <div class="stat-card card">
          <div class="stat-icon" style="background-color: rgba(139, 92, 246, 0.1);">
            📊
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.month_hours }}</div>
            <div class="stat-label">本月工时（小时）</div>
          </div>
        </div>
      </div>
      
      <div class="charts-section grid grid-cols-2">
        <div class="card">
          <div class="card-header">
            <h3 class="card-title">本周最耗时项目</h3>
          </div>
          <div v-if="stats.top_projects.length === 0" class="empty-state">
            <p class="text-muted">暂无数据</p>
          </div>
          <div v-else class="projects-list">
            <div 
              v-for="(project, index) in stats.top_projects" 
              :key="project.id"
              class="project-item"
            >
              <div class="project-rank">{{ index + 1 }}</div>
              <div 
                class="project-color"
                :style="{ backgroundColor: project.color }"
              ></div>
              <div class="project-info">
                <div class="project-name">{{ project.name }}</div>
                <div class="project-bar">
                  <div 
                    class="bar-fill"
                    :style="{ 
                      width: getPercentage(project.hours, maxHours) + '%',
                      backgroundColor: project.color
                    }"
                  ></div>
                </div>
              </div>
              <div class="project-hours">{{ project.hours }}h</div>
            </div>
          </div>
        </div>
        
        <div class="card">
          <div class="card-header">
            <h3 class="card-title">近7日工时趋势</h3>
          </div>
          <div ref="trendChartRef" class="chart-container"></div>
        </div>
      </div>
      
      <div class="quick-actions card">
        <h3 class="section-title">快捷操作</h3>
        <div class="actions-grid">
          <router-link to="/time-entry" class="action-item">
            <div class="action-icon" style="background-color: rgba(59, 130, 246, 0.1);">
              ⏱️
            </div>
            <span class="action-label">记录工时</span>
          </router-link>
          <router-link to="/projects" class="action-item">
            <div class="action-icon" style="background-color: rgba(34, 197, 94, 0.1);">
              📁
            </div>
            <span class="action-label">项目管理</span>
          </router-link>
          <router-link to="/stats" class="action-item">
            <div class="action-icon" style="background-color: rgba(139, 92, 246, 0.1);">
              📈
            </div>
            <span class="action-label">统计分析</span>
          </router-link>
          <router-link to="/reports" class="action-item">
            <div class="action-icon" style="background-color: rgba(245, 158, 11, 0.1);">
              📋
            </div>
            <span class="action-label">周报月报</span>
          </router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { statsApi } from '@/api'
import type { DashboardStats } from '@/types'
import * as echarts from 'echarts'
import dayjs from 'dayjs'

const loading = ref(true)
const stats = ref<DashboardStats>({
  today_hours: 0,
  week_hours: 0,
  month_hours: 0,
  top_projects: [],
  daily_trend: []
})

const trendChartRef = ref<HTMLElement | null>(null)
let trendChart: echarts.ECharts | null = null

const today = computed(() => {
  return dayjs().format('YYYY年MM月DD日 dddd')
})

const maxHours = computed(() => {
  if (stats.value.top_projects.length === 0) return 1
  return Math.max(...stats.value.top_projects.map(p => p.hours), 1)
})

const getPercentage = (value: number, max: number) => {
  return (value / max) * 100
}

const loadStats = async () => {
  loading.value = true
  try {
    const response = await statsApi.getDashboard()
    stats.value = response.data
    nextTick(() => {
      initTrendChart()
    })
  } catch (error) {
    console.error('加载统计数据失败:', error)
  } finally {
    loading.value = false
  }
}

import { nextTick } from 'vue'

const initTrendChart = () => {
  if (!trendChartRef.value) return
  
  if (trendChart) {
    trendChart.dispose()
  }
  
  trendChart = echarts.init(trendChartRef.value)
  
  const dates = stats.value.daily_trend.map(t => {
    const d = dayjs(t.date)
    return `${d.month() + 1}/${d.date()}`
  })
  const hours = stats.value.daily_trend.map(t => t.hours)
  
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
        color: '#64748b'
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
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 6,
        lineStyle: {
          color: '#3b82f6',
          width: 2
        },
        itemStyle: {
          color: '#3b82f6'
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(59, 130, 246, 0.3)' },
            { offset: 1, color: 'rgba(59, 130, 246, 0.05)' }
          ])
        }
      }
    ]
  }
  
  trendChart.setOption(option)
}

const handleResize = () => {
  if (trendChart) {
    trendChart.resize()
  }
}

onMounted(() => {
  loadStats()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (trendChart) {
    trendChart.dispose()
  }
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.dashboard-page {
  max-width: 1200px;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 4px;
}

.page-subtitle {
  font-size: 14px;
}

.loading-center {
  display: flex;
  justify-content: center;
  padding: 60px;
}

.stats-cards {
  margin-bottom: 24px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 24px;
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  flex-shrink: 0;
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1;
}

.stat-label {
  font-size: 14px;
  color: var(--text-secondary);
  margin-top: 4px;
}

.charts-section {
  margin-bottom: 24px;
}

.projects-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.project-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.project-rank {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background-color: var(--bg-color);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  flex-shrink: 0;
}

.project-rank:nth-child(1) {
  background-color: rgba(245, 158, 11, 0.1);
  color: #f59e0b;
}

.project-color {
  width: 8px;
  height: 32px;
  border-radius: 4px;
  flex-shrink: 0;
}

.project-info {
  flex: 1;
  min-width: 0;
}

.project-name {
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 6px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.project-bar {
  height: 6px;
  background-color: var(--bg-color);
  border-radius: 3px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.3s ease;
}

.project-hours {
  font-size: 16px;
  font-weight: 600;
  color: var(--primary-color);
  flex-shrink: 0;
}

.chart-container {
  height: 280px;
  width: 100%;
}

.quick-actions {
  padding: 24px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 20px;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.action-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 24px;
  background-color: var(--bg-color);
  border-radius: 12px;
  text-decoration: none;
  transition: all 0.2s;
}

.action-item:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow);
  text-decoration: none;
}

.action-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.action-label {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
}

@media (max-width: 768px) {
  .grid-cols-3 {
    grid-template-columns: 1fr;
  }
  
  .grid-cols-2 {
    grid-template-columns: 1fr;
  }
  
  .actions-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
