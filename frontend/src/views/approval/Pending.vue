<template>
  <div class="page-container">
    <div class="page-header">
      <h2>待审批</h2>
    </div>

    <el-card shadow="hover">
      <el-table :data="tableData" style="width: 100%" v-loading="loading">
        <el-table-column prop="applicant_name" label="申请人" width="120" />
        <el-table-column prop="leave_type_name" label="类型" width="100" />
        <el-table-column label="时间">
          <template #default="{ row }">
            {{ row.start_date }} ~ {{ row.end_date }}
          </template>
        </el-table-column>
        <el-table-column prop="days" label="天数" width="80" />
        <el-table-column prop="reason" label="原因" show-overflow-tooltip />
        <el-table-column prop="created_at" label="申请时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button text type="success" @click="handleApprove(row)">
              通过
            </el-button>
            <el-button text type="danger" @click="handleReject(row)">
              拒绝
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="fetchData"
        @current-change="fetchData"
        style="margin-top: 20px; justify-content: flex-end;"
      />
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form :model="approvalForm" label-width="80px">
        <el-form-item label="审批意见">
          <el-input
            v-model="approvalForm.comment"
            type="textarea"
            :rows="3"
            placeholder="请输入审批意见（可选）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button
          :type="approvalForm.action === 'approve' ? 'success' : 'danger'"
          @click="confirmApproval"
          :loading="submitting"
        >
          确认
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { approvalApi } from '@/api/approval'
import { leaveApi } from '@/api/leave'
import dayjs from 'dayjs'

const loading = ref(false)
const submitting = ref(false)
const tableData = ref([])
const dialogVisible = ref(false)
const dialogTitle = ref('')

const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0
})

const approvalForm = reactive({
  leave_request: null,
  action: '',
  comment: ''
})

const formatDate = (date) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm')
}

const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize
    }
    const res = await leaveApi.getPendingApproval(params)
    tableData.value = res.data.results || res.data
    pagination.total = res.data.count || res.data.length || 0
  } catch (error) {
    console.error('获取数据失败', error)
  } finally {
    loading.value = false
  }
}

const handleApprove = (row) => {
  approvalForm.leave_request = row.id
  approvalForm.action = 'approve'
  approvalForm.comment = ''
  dialogTitle.value = '审批通过'
  dialogVisible.value = true
}

const handleReject = (row) => {
  approvalForm.leave_request = row.id
  approvalForm.action = 'reject'
  approvalForm.comment = ''
  dialogTitle.value = '审批拒绝'
  dialogVisible.value = true
}

const confirmApproval = async () => {
  submitting.value = true
  try {
    if (approvalForm.action === 'approve') {
      await leaveApi.approveRequest(approvalForm.leave_request)
    } else {
      await leaveApi.rejectRequest(approvalForm.leave_request)
    }
    ElMessage.success('审批成功')
    dialogVisible.value = false
    fetchData()
  } catch (error) {
    console.error('审批失败', error)
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style lang="scss" scoped>
</style>
