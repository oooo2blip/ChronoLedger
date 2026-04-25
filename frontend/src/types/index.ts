export interface User {
  id: number
  username: string
  email: string
  avatar: string
  created_at: string
}

export interface Project {
  id: number
  name: string
  color: string
  description: string
  user_id: number
  created_at: string
}

export interface Tag {
  id: number
  name: string
  user_id: number
}

export interface Task {
  id: number
  name: string
  description: string
  project_id: number
  project_name: string
  project_color: string
  tags: Tag[]
  created_at: string
}

export interface TimeEntry {
  id: number
  start_time: string
  end_time: string
  duration: number
  duration_hours: number
  notes: string
  task_id: number
  task_name: string
  project_id: number
  project_name: string
  project_color: string
  tags: Tag[]
  created_at: string
}

export interface DashboardStats {
  today_hours: number
  week_hours: number
  month_hours: number
  top_projects: ProjectHours[]
  daily_trend: DailyTrend[]
}

export interface ProjectHours {
  id: number
  name: string
  color: string
  hours: number
}

export interface DailyTrend {
  date: string
  hours: number
}

export interface ProjectStats {
  pie_data: PieData[]
  bar_data: BarData[]
  labels: string[]
  period: string
}

export interface PieData {
  id: number
  name: string
  color: string
  hours: number
  percentage: number
}

export interface BarData {
  id: number
  name: string
  color: string
  daily_hours: number[]
}

export interface Report {
  start_date: string
  end_date: string
  total_hours: number
  entry_count: number
  projects: ReportProject[]
  daily_summary: DailySummary[]
}

export interface ReportProject {
  id: number
  name: string
  color: string
  hours: number
  tasks: ReportTask[]
}

export interface ReportTask {
  id: number
  name: string
  hours: number
}

export interface DailySummary {
  date: string
  hours: number
  entry_count: number
}

export interface LoginForm {
  username: string
  password: string
}

export interface RegisterForm {
  username: string
  email: string
  password: string
}

export interface TimeEntryForm {
  start_time: string
  end_time: string
  task_id: number
  notes: string
}
