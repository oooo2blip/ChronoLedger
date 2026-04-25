<template>
  <div class="stats-page">
    <div class="page-header">
      <h2 class="page-title">统计分析</h2>
      <div class="period-selector">
        <button 
          class="period-btn"
          :class="{ active: period === 'week' }"
          @click="period = 'week'"
        >
          本周
        </button>
        <button 
          class="period-btn"
          :class="{ active: period === 'month' }"
          @click="period = 'month'"
        >
          本月
        </button>
      </div>
    </div>
    
    <div v-if="loading" class="loading-center">
      <div class="spinner"></div>
    </div>
    
    <div v-else>
      <div class="charts-grid grid grid-cols-2">
        <div class="card">
          <div class="card-header">
            <h3 class="card-title">各项目时间占比</h3>
          </div>
          <div v-if="projectStats.pie_data.length === 0" class="empty-state">
            <p class="text-muted">暂无数据</p>
          </div>
          <div v-else class="chart-wrapper">
            <div ref="pieChartRef" class="chart-container"></div>
            <div class="pie-legend">
              <div 
                v-for="item in projectStats.pie_data" 
                :key="item.id"
                class="legend-item"
              >
                <div 
                  class="legend-color"
                  :style="{ backgroundColor: item.color }"
                ></div>
                <span class="legend-name">{{ item.name }}</span>
                <span class="legend-hours">{{ item.hours }}h</span>
                <span class="legend-percent">{{ item.percentage }}%</span>
              </div>
            </div>
          </div>
        </div>
        
        <div class="card">
          <div class="card-header">
            <h3 class="card-title">日投入对比</h3>
          </div>
          <div v-if="projectStats.pie_data.length === 0" class="empty-state">
            <p class="text-muted">暂无数据</p>
          </div>
          <div v-else ref="barChartRef" class="chart-container"></div>
        </div>
      </div>
      
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">详细统计</h3>
        </div>
        <div v-if="projectStats.pie_data.length === 0" class="empty-state">
          <p class="text-muted">暂无数据</p>
        </div>
        <div v-else class="stats-table">
          <table>
            <thead>
              <tr>
                <th>项目</th>
                <th>总工时</th>
                <th>占比</th>
                <th>日均工时</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in projectStats.pie_data" :key="item.id">
                <td>
                  <div class="project-cell">
                    <div 
                      class="project-color"
                      :style="{ backgroundColor: item.color }"
                    ></div>
                    <span>{{ item.name }}</span>
                  </div>
                </td>
                <td class="hours-cell">{{ item.hours }}h</td>
                <td>
                  <div class="percent-bar">
                    <div 
                      class="bar-fill"
                      :style="{ 
                        width: item.percentage + '%',
                        backgroundColor: item.color
                      }"
                    ></div>
                    <span class="percent-text">{{ item.percentage }}%</span>
                  </div>
                </td>
                <td class="hours-cell">{{ (item.hours / (period === 'week' ? 7 : 30)).toFixed(1) }}h</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, onUnmounted } from 'vue'
import { statsApi } from '@/api'
import type { ProjectStats } from '@/types'
import * as echarts from 'echarts'

const loading = ref(true)
const period = ref<'week' | 'month'>('week')
const projectStats = ref<ProjectStats>({
  pie_data: [],
  bar_data: [],
  labels: [],
  period: 'week'
})

const pieChartRef = ref<HTMLElement | null>(null)
const barChartRef = ref<HTMLElement | null>(null)
let pieChart: echarts.ECharts | null = null
let barChart: echarts.ECharts | null = null

const loadStats = async () => {
  loading.value = true
  try {
    const response = await statsApi.getProjectStats(period.value)
    projectStats.value = response.data
    nextTick(() => {
      initPieChart()
      initBarChart()
    })
  } catch (error) {
    console.error('加载统计数据失败:', error)
  } finally {
    loading.value = false
  }
}

import { nextTick } from 'vue'

const initPieChart = () => {
  if (!pieChartRef.value) return
  
  if (pieChart) {
    pieChart.dispose()
  }
  
  pieChart = echarts.init(pieChartRef.value)
  
  const data = projectStats.value.pie_data.map(item => ({
    value: item.hours,
    name: item.name,
    itemStyle: { color: item.color }
  }))
  
  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}<br/>{c}小时 ({d}%)'
    },
    series: [
      {
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['50%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 8,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 14,
            fontWeight: 'bold'
          }
        },
        labelLine: {
          show: false
        },
        data: data
      }
    ]
  }
  
  pieChart.setOption(option)
}

const initBarChart = () => {
  if (!barChartRef.value) return
  
  if (barChart) {
    barChart.dispose()
  }
  
  barChart = echarts.init(barChartRef.value)
  
  const series = projectStats.value.bar_data.map(item => ({
    name: item.name,
    type: 'bar',
    stack: 'total',
    emphasis: {
      focus: 'series'
    },
    itemStyle: {
      color: item.color
    },
    data: item.daily_hours
  }))
  
  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    legend: {
      type: 'scroll',
      bottom: 0
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: projectStats.value.labels,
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
    series: series
  }
  
  barChart.setOption(option)
}

const handleResize = () => {
  if (pieChart) {
    pieChart.resize()
  }
  if (barChart) {
    barChart.resize()
  }
}

watch(period, () => {
  loadStats()
})

onMounted(() => {
  loadStats()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (pieChart) {
    pieChart.dispose()
  }
  if (barChart) {
    barChart.dispose()
  }
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.stats-page {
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

.period-selector {
  display: flex;
  gap: 8px;
}

.period-btn {
  padding: 8px 16px;
  background-color: white;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
  transition: all 0.2s;
}

.period-btn:hover {
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.period-btn.active {
  background-color: var(--primary-color);
  border-color: var(--primary-color);
  color: white;
}

.loading-center {
  display: flex;
  justify-content: center;
  padding: 60px;
}

.charts-grid {
  margin-bottom: 24px;
}

.chart-wrapper {
  display: flex;
  flex-direction: column;
}

.chart-container {
  height: 280px;
  width: 100%;
}

.pie-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 16px;
  padding: 0 8px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
}

.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 3px;
}

.legend-name {
  color: var(--text-primary);
}

.legend-hours {
  color: var(--primary-color);
  font-weight: 500;
}

.legend-percent {
  color: var(--text-secondary);
}

.stats-table table {
  width: 100%;
  border-collapse: collapse;
}

.stats-table th,
.stats-table td {
  padding: 14px 16px;
  text-align: left;
  border-bottom: 1px solid var(--border-color);
}

.stats-table th {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  background-color: var(--bg-color);
}

.stats-table tr:last-child td {
  border-bottom: none;
}

.project-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.project-cell .project-color {
  width: 8px;
  height: 24px;
  border-radius: 4px;
}

.hours-cell {
  font-weight: 600;
  color: var(--primary-color);
}

.percent-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  max-width: 200px;
}

.percent-bar .bar-fill {
  height: 8px;
  border-radius: 4px;
  min-width: 0;
  max-width: 100px;
  flex: 1;
}

.percent-text {
  font-size: 13px;
  color: var(--text-secondary);
  min-width: 40px;
}

@media (max-width: 768px) {
  .grid-cols-2 {
    grid-template-columns: 1fr;
  }
  
  .stats-table {
    overflow-x: auto;
  }
}
</style>
