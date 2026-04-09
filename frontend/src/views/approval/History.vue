<template>
  <div class="page-container">
    <div class="page-header">
      <h2>审批历史</h2>
    </div>

    <el-card shadow="hover">
      <el-table :data="tableData" style="width: 100%" v-loading="loading">
        <el-table-column label="申请人" width="120">
          <template #default="{ row }">
            {{ row.leave_request?.applicant_name || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="假期类型" width="100">
          <template #default="{ row }">
            {{ row.leave_request?.leave_type_name || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="action_display" label="操作" width="100">
          <template #default="{ row }">
            <el-tag :type="getActionType(row.action)">
              {{ row.action_display }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="comment" label="审批意见" show-overflow-tooltip />
        <el-table-column prop="created_at" label="审批时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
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
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { approvalApi } from '@/api/approval'
import dayjs from 'dayjs'

const loading = ref(false)
const tableData = ref([])

const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0
})

const getActionType = (action) => {
  const types = {
    approve: 'success',
    reject: 'danger',
    return: 'warning'
  }
  return types[action] || 'info'
}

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
    const res = await approvalApi.getHistory(params)
    tableData.value = res.data.results || res.data
    pagination.total = res.data.count || res.data.length || 0
  } catch (error) {
    console.error('获取数据失败', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style lang="scss" scoped>
</style>
