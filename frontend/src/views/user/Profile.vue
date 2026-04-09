<template>
  <div class="page-container">
    <div class="page-header">
      <h2>个人中心</h2>
    </div>

    <el-row :gutter="20">
      <el-col :span="8">
        <el-card shadow="hover">
          <div class="user-profile">
            <el-avatar :size="100" :src="userStore.user?.avatar">
              {{ userStore.user?.username?.charAt(0).toUpperCase() }}
            </el-avatar>
            <h3>{{ userStore.user?.username }}</h3>
            <p>{{ userStore.user?.email }}</p>
            <el-tag>{{ userStore.user?.role === 'admin' ? '管理员' : userStore.user?.role === 'manager' ? '部门经理' : '普通员工' }}</el-tag>
          </div>
        </el-card>
      </el-col>

      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <span>假期余额</span>
          </template>
          <el-row :gutter="20">
            <el-col :span="12">
              <div class="leave-balance">
                <div class="balance-label">年假</div>
                <div class="balance-value">{{ leaveRecord.annual_leave_remaining || 0 }} 天</div>
              </div>
            </el-col>
            <el-col :span="12">
              <div class="leave-balance">
                <div class="balance-label">病假</div>
                <div class="balance-value">{{ leaveRecord.sick_leave_remaining || 0 }} 天</div>
              </div>
            </el-col>
          </el-row>
        </el-card>

        <el-card shadow="hover" style="margin-top: 20px;">
          <template #header>
            <span>基本信息</span>
          </template>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="用户名">
              {{ userStore.user?.username }}
            </el-descriptions-item>
            <el-descriptions-item label="邮箱">
              {{ userStore.user?.email }}
            </el-descriptions-item>
            <el-descriptions-item label="姓名">
              {{ userStore.user?.first_name }} {{ userStore.user?.last_name }}
            </el-descriptions-item>
            <el-descriptions-item label="手机">
              {{ userStore.user?.phone || '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="部门">
              {{ userStore.user?.department_name || '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="直属上级">
              {{ userStore.user?.manager_name || '-' }}
            </el-descriptions-item>
            <el-descriptions-item label="注册时间">
              {{ formatDate(userStore.user?.date_joined) }}
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { userApi } from '@/api/user'
import dayjs from 'dayjs'

const userStore = useUserStore()

const leaveRecord = ref({
  annual_leave_remaining: 0,
  sick_leave_remaining: 0
})

const formatDate = (date) => {
  return date ? dayjs(date).format('YYYY-MM-DD HH:mm') : '-'
}

const fetchLeaveRecord = async () => {
  try {
    const res = await userApi.getLeaveRecord()
    if (res.data) {
      leaveRecord.value = res.data
    }
  } catch (error) {
    console.error('获取假期记录失败', error)
  }
}

onMounted(() => {
  fetchLeaveRecord()
})
</script>

<style lang="scss" scoped>
.user-profile {
  text-align: center;
  padding: 20px 0;

  h3 {
    margin: 15px 0 5px;
    color: #303133;
  }

  p {
    margin: 0 0 10px;
    color: #909399;
  }
}

.leave-balance {
  text-align: center;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 8px;

  .balance-label {
    color: #909399;
    margin-bottom: 10px;
  }

  .balance-value {
    font-size: 32px;
    font-weight: bold;
    color: #409eff;
  }
}
</style>
