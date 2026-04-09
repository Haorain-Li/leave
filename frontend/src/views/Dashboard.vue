<template>
  <div class="dashboard">
    <div class="welcome-section">
      <h2>欢迎回来，{{ userStore.user?.username }}</h2>
      <p>今天是 {{ currentDate }}，祝您工作愉快！</p>
    </div>

    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #409eff 0%, #66b1ff 100%);">
            <el-icon size="28"><Calendar /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.myRequests }}</div>
            <div class="stat-label">我的请假</div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #e6a23c 0%, #ebb563 100%);">
            <el-icon size="28"><Clock /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.pending }}</div>
            <div class="stat-label">待审批</div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);">
            <el-icon size="28"><Checked /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.approved }}</div>
            <div class="stat-label">已通过</div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #909399 0%, #a6a9ad 100%);">
            <el-icon size="28"><Timer /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ leaveRecord.annual_leave_remaining || 0 }}</div>
            <div class="stat-label">剩余年假</div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #f56c6c 0%, #f78989 100%);">
            <el-icon size="28"><Warning /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ leaveRecord.sick_leave_remaining || 0 }}</div>
            <div class="stat-label">剩余病假</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="content-row">
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>最近请假记录</span>
              <el-button text type="primary" @click="$router.push('/leave/my')">
                查看全部
              </el-button>
            </div>
          </template>
          <el-table :data="recentLeaves" style="width: 100%">
            <el-table-column prop="leave_type_name" label="类型" width="100" />
            <el-table-column label="时间">
              <template #default="{ row }">
                {{ row.start_date }} ~ {{ row.end_date }}
              </template>
            </el-table-column>
            <el-table-column prop="days" label="天数" width="80" />
            <el-table-column prop="status_display" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)">
                  {{ row.status_display }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <span>快速操作</span>
          </template>
          <div class="quick-actions">
            <el-button
              type="primary"
              size="large"
              class="action-btn"
              @click="$router.push('/leave/apply')"
            >
              <el-icon><Plus /></el-icon>
              申请请假
            </el-button>
            <el-button
              type="warning"
              size="large"
              class="action-btn"
              @click="$router.push('/approval/pending')"
              v-if="userStore.isManager"
            >
              <el-icon><Checked /></el-icon>
              审批请假
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useUserStore } from '@/stores/user'
import { leaveApi } from '@/api/leave'
import { userApi } from '@/api/user'
import dayjs from 'dayjs'

const userStore = useUserStore()

const currentDate = computed(() => dayjs().format('YYYY年MM月DD日 dddd'))

const stats = ref({
  myRequests: 0,
  pending: 0,
  approved: 0
})

const recentLeaves = ref([])

const leaveRecord = ref({
  annual_leave_remaining: 0,
  sick_leave_remaining: 0
})

const getStatusType = (status) => {
  const types = {
    draft: 'info',
    pending: 'warning',
    approved: 'success',
    rejected: 'danger',
    cancelled: 'info'
  }
  return types[status] || 'info'
}

const fetchData = async () => {
  try {
    const [myRes, pendingRes, leaveRes] = await Promise.all([
      leaveApi.getMyRequests({ page_size: 5 }),
      userStore.isManager ? leaveApi.getPendingApproval({ page_size: 5 }) : Promise.resolve({ data: { results: [] } }),
      userApi.getLeaveRecord()
    ])

    recentLeaves.value = myRes.data.results || myRes.data
    stats.value.myRequests = myRes.data.count || myRes.data.length || 0
    stats.value.pending = pendingRes.data.count || pendingRes.data.length || 0

    const approvedRes = await leaveApi.getMyRequests({ status: 'approved' })
    stats.value.approved = approvedRes.data.count || approvedRes.data.length || 0

    // 更新假期记录
    if (leaveRes.data) {
      leaveRecord.value = leaveRes.data
    }
  } catch (error) {
    console.error('获取数据失败', error)
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style lang="scss" scoped>
.dashboard {
  .welcome-section {
    margin-bottom: 20px;

    h2 {
      margin: 0 0 5px;
      color: #303133;
    }

    p {
      margin: 0;
      color: #909399;
    }
  }

  .stats-row {
    margin-bottom: 20px;
  }

  .stat-card {
    :deep(.el-card__body) {
      display: flex;
      align-items: center;
      gap: 20px;
      padding: 24px;
    }

    .stat-icon {
      width: 70px;
      height: 70px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #fff;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
      transition: var(--transition);

      &:hover {
        transform: scale(1.05);
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.15);
      }
    }

    .stat-info {
      flex: 1;

      .stat-value {
        font-size: 32px;
        font-weight: bold;
        color: #303133;
        margin-bottom: 4px;
      }

      .stat-label {
        color: #909399;
        font-size: 14px;
      }
    }
  }

  .content-row {
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .quick-actions {
      display: flex;
      flex-direction: column;
      gap: 15px;
      align-items: stretch;

      .action-btn {
        width: 100%;
        height: 50px;
        font-size: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        
        .el-icon {
          margin-right: 6px;
        }
      }
    }
  }
}
</style>
