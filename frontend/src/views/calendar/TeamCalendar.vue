<template>
  <div class="page-container">
    <div class="page-header">
      <h2>团队日历</h2>
    </div>

    <el-card shadow="hover">
      <div class="calendar-header">
        <div class="filter-section">
          <el-select v-model="selectedDepartment" @change="handleDepartmentChange" placeholder="选择部门" :loading="loading.departments">
            <el-option label="全部部门" value="" />
            <el-option
              v-for="dept in departments"
              :key="dept.id"
              :label="dept.name"
              :value="dept.id"
            />
          </el-select>
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            @change="handleDateRangeChange"
            style="margin-left: 10px"
          />
        </div>
        <el-button type="primary" @click="refreshCalendar" :loading="loading.calendar">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>

      <div class="calendar-container" v-loading="loading.calendar">
        <el-calendar v-model="currentDate">
          <template #dateCell="{ date, data }">
            <div class="calendar-cell" @click="handleDateClick(date)">
              <span class="date">{{ data.day }}</span>
              <div class="leave-events">
                <div
                  v-for="event in getLeaveEvents(date)"
                  :key="event.id"
                  :class="['leave-event', event.type, event.status]"
                  :title="`${event.user}: ${event.typeName} (${event.days}天) - ${event.status === 'pending' ? '待审批' : '已批准'}`"
                  @click.stop="handleEventClick(event)"
                >
                  {{ event.user }}
                </div>
              </div>
              <div class="event-count" v-if="getLeaveEvents(date).length > 0">
                {{ getLeaveEvents(date).length }}人请假
              </div>
            </div>
          </template>
        </el-calendar>
      </div>

      <div class="conflict-alerts">
        <h3>冲突预警</h3>
        <el-alert
          v-for="alert in conflictAlerts"
          :key="alert.id"
          :title="alert.message"
          type="warning"
          :closable="false"
          show-icon
        />
        <el-empty v-if="conflictAlerts.length === 0" description="暂无冲突预警" />
      </div>

      <!-- 请假详情弹窗 -->
      <el-dialog
        v-model="dialogVisible"
        :title="selectedEvent ? '请假详情' : ''"
        width="500px"
      >
        <div v-if="selectedEvent" class="event-details">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="申请人">{{ selectedEvent.user }}</el-descriptions-item>
            <el-descriptions-item label="假期类型">{{ selectedEvent.typeName }}</el-descriptions-item>
            <el-descriptions-item label="请假天数">{{ selectedEvent.days }}天</el-descriptions-item>
            <el-descriptions-item label="状态">{{ selectedEvent.status === 'pending' ? '待审批' : '已批准' }}</el-descriptions-item>
          </el-descriptions>
        </div>
        <template #footer>
          <span class="dialog-footer">
            <el-button @click="dialogVisible = false">关闭</el-button>
          </span>
        </template>
      </el-dialog>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { userApi, departmentApi } from '@/api/user'
import { leaveApi } from '@/api/leave'
import { Refresh } from '@element-plus/icons-vue'

const currentDate = ref(new Date())
const selectedDepartment = ref('')
const dateRange = ref([])
const departments = ref([])
const leaveRequests = ref([])
const conflictAlerts = ref([])
const dialogVisible = ref(false)
const selectedEvent = ref(null)
const loading = reactive({
  departments: false,
  calendar: false
})

// 缓存请假事件，避免重复计算
const leaveEventsCache = ref(new Map())

// 获取部门列表
const fetchDepartments = async () => {
  loading.departments = true
  try {
    const res = await departmentApi.getList()
    departments.value = res.data.results
  } catch (error) {
    console.error('获取部门列表失败', error)
    ElMessage.error('获取部门列表失败')
  } finally {
    loading.departments = false
  }
}

// 获取请假请求
const fetchLeaveRequests = async () => {
  loading.calendar = true
  leaveEventsCache.value.clear() // 清空缓存
  try {
    const params = {}
    if (selectedDepartment.value) {
      params.department = selectedDepartment.value
    }
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    const res = await leaveApi.getTeamRequests(params)
    leaveRequests.value = res.data.results
    checkConflicts()
  } catch (error) {
    console.error('获取请假请求失败', error)
    ElMessage.error('获取请假请求失败')
  } finally {
    loading.calendar = false
  }
}

// 处理部门变化
const handleDepartmentChange = () => {
  fetchLeaveRequests()
}

// 处理日期范围变化
const handleDateRangeChange = () => {
  fetchLeaveRequests()
}

// 刷新日历
const refreshCalendar = () => {
  fetchLeaveRequests()
  ElMessage.success('日历已刷新')
}

// 获取指定日期的请假事件（带缓存）
const getLeaveEvents = (date) => {
  const dateStr = date.toISOString().split('T')[0]
  
  // 检查缓存
  if (leaveEventsCache.value.has(dateStr)) {
    return leaveEventsCache.value.get(dateStr)
  }
  
  const events = leaveRequests.value.filter(request => {
    const startDate = new Date(request.start_date)
    const endDate = new Date(request.end_date)
    return date >= startDate && date <= endDate
  }).map(request => ({
    id: request.id,
    user: request.applicant_name,
    type: request.leave_type_name === '年假' ? 'annual' : request.leave_type_name === '病假' ? 'sick' : 'other',
    typeName: request.leave_type_name,
    days: request.days,
    status: request.status
  }))
  
  // 缓存结果
  leaveEventsCache.value.set(dateStr, events)
  return events
}

// 检查冲突
const checkConflicts = () => {
  const alerts = []
  
  // 按日期分组
  const leaveByDate = {}
  leaveRequests.value.forEach(request => {
    const startDate = new Date(request.start_date)
    const endDate = new Date(request.end_date)
    
    // 确保日期范围有效
    if (startDate <= endDate) {
      for (let d = new Date(startDate); d <= endDate; d.setDate(d.getDate() + 1)) {
        const dateStr = d.toISOString().split('T')[0]
        if (!leaveByDate[dateStr]) {
          leaveByDate[dateStr] = []
        }
        leaveByDate[dateStr].push(request)
      }
    }
  })
  
  // 检查每天的冲突
  Object.entries(leaveByDate).forEach(([date, leaves]) => {
    // 按部门分组
    const deptLeaves = {}
    
    leaves.forEach(leave => {
      if (leave.department_name) {
        if (!deptLeaves[leave.department_name]) {
          deptLeaves[leave.department_name] = []
        }
        deptLeaves[leave.department_name].push({
          user: leave.applicant_name,
          role: leave.applicant_role || 'employee',
          status: leave.status
        })
      }
    })
    
    // 检查每个部门
    Object.entries(deptLeaves).forEach(([deptName, deptEmployees]) => {
      // 只考虑已批准的请假
      const approvedEmployees = deptEmployees.filter(emp => emp.status === 'approved')
      const totalEmployees = deptEmployees.length
      
      // 检查部门经理是否请假（包括已批准和待审批）
      const hasManager = deptEmployees.some(emp => emp.role === 'manager' || emp.role === 'admin')
      const approvedManagers = approvedEmployees.filter(emp => emp.role === 'manager' || emp.role === 'admin')
      
      if (hasManager) {
        // 检查部门是否有其他员工请假
        const otherEmployees = deptEmployees.filter(emp => emp.role !== 'manager' && emp.role !== 'admin')
        const approvedOtherEmployees = approvedEmployees.filter(emp => emp.role !== 'manager' && emp.role !== 'admin')
        
        if (approvedManagers.length > 0) {
          if (approvedOtherEmployees.length > 0) {
            alerts.push({
              id: `${deptName}-${date}-manager`,
              message: `${date} ${deptName} 部门经理和${approvedOtherEmployees.length}名员工同时请假，请注意工作安排`
            })
          } else if (approvedManagers.length === 1) {
            alerts.push({
              id: `${deptName}-${date}-only-manager`,
              message: `${date} ${deptName} 部门只有经理请假，请注意工作安排`
            })
          } else if (approvedManagers.length >= 2) {
            alerts.push({
              id: `${deptName}-${date}-multiple-managers`,
              message: `${date} ${deptName} 部门${approvedManagers.length}位管理者同时请假，请注意工作安排`
            })
          }
        }
      }
      
      // 检查部门请假人数过多（已批准的）
      if (approvedEmployees.length >= 3) {
        alerts.push({
          id: `${deptName}-${date}-many`,
          message: `${date} ${deptName} 部门${approvedEmployees.length}人同时请假，请注意工作安排`
        })
      }
      
      // 检查待审批的请假可能导致的冲突
      const pendingManagers = deptEmployees.filter(emp => (emp.role === 'manager' || emp.role === 'admin') && emp.status === 'pending')
      if (pendingManagers.length > 0 && approvedManagers.length > 0) {
        alerts.push({
          id: `${deptName}-${date}-pending-manager`,
          message: `${date} ${deptName} 部门有管理者请假待审批，可能导致工作安排冲突`
        })
      }
    })
  })
  
  // 去重，避免重复预警
  const uniqueAlerts = []
  const alertIds = new Set()
  alerts.forEach(alert => {
    if (!alertIds.has(alert.id)) {
      alertIds.add(alert.id)
      uniqueAlerts.push(alert)
    }
  })
  
  conflictAlerts.value = uniqueAlerts
}

// 处理日期点击
const handleDateClick = (date) => {
  const events = getLeaveEvents(date)
  if (events.length > 0) {
    ElMessage.info(`该日期有${events.length}人请假`)
  }
}

// 处理事件点击
const handleEventClick = (event) => {
  selectedEvent.value = event
  dialogVisible.value = true
}

onMounted(() => {
  fetchDepartments()
  fetchLeaveRequests()
})
</script>

<style lang="scss" scoped>
.calendar-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 10px;
}

.filter-section {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.calendar-container {
  margin-bottom: 30px;
}

.calendar-cell {
  height: 120px;
  display: flex;
  flex-direction: column;
  padding: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  
  &:hover {
    background-color: #f5f7fa;
  }
}

.date {
  font-size: 14px;
  font-weight: bold;
  margin-bottom: 8px;
}

.leave-events {
  flex: 1;
  overflow: hidden;
  margin-bottom: 4px;
}

.leave-event {
  font-size: 12px;
  padding: 2px 4px;
  margin-bottom: 2px;
  border-radius: 4px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  cursor: pointer;
  transition: all 0.2s ease;
  
  &:hover {
    transform: translateY(-1px);
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  }
}

.leave-event.annual {
  background-color: #e6f7ff;
  color: #1890ff;
}

.leave-event.sick {
  background-color: #fff1f0;
  color: #ff4d4f;
}

.leave-event.other {
  background-color: #f6ffed;
  color: #52c41a;
}

.leave-event.pending {
  opacity: 0.7;
  border: 1px dashed currentColor;
}

.leave-event.approved {
  opacity: 1;
  border: 1px solid currentColor;
}

.event-count {
  font-size: 11px;
  color: #909399;
  text-align: right;
  margin-top: 4px;
}

.conflict-alerts {
  margin-top: 20px;
}

.conflict-alerts h3 {
  margin-bottom: 15px;
  font-size: 16px;
  font-weight: bold;
  color: #303133;
}

.event-details {
  padding: 10px 0;
}

.dialog-footer {
  text-align: right;
}

// 响应式设计
@media (max-width: 768px) {
  .calendar-header {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .filter-section {
    width: 100%;
  }
  
  .el-select,
  .el-date-picker {
    width: 100%;
    margin-left: 0 !important;
  }
  
  .calendar-cell {
    height: 100px;
  }
}
</style>