<template>
  <div class="page-container">
    <div class="page-header">
      <h2>请假申请</h2>
    </div>

    <el-card shadow="hover">
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
        style="max-width: 600px;"
      >
        <el-form-item label="假期类型" prop="leave_type">
          <el-select
            v-model="form.leave_type"
            placeholder="请选择假期类型"
            style="width: 100%;"
          >
            <el-option
              v-for="item in leaveTypes"
              :key="item.id"
              :label="item.name"
              :value="item.id"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="请假时间" prop="dateRange">
          <el-date-picker
            v-model="form.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            style="width: 100%;"
            @change="calculateDays"
          />
        </el-form-item>

        <el-form-item label="请假天数" prop="days">
          <el-input-number
            v-model="form.days"
            :min="0.5"
            :max="30"
            :step="0.5"
            :precision="1"
          />
        </el-form-item>

        <el-form-item label="请假原因" prop="reason">
          <el-input
            v-model="form.reason"
            type="textarea"
            :rows="4"
            placeholder="请输入请假原因"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="附件">
          <el-upload
            v-model:file-list="fileList"
            :action="uploadUrl"
            :limit="1"
            :on-success="handleUploadSuccess"
          >
            <el-button type="primary">上传附件</el-button>
            <template #tip>
              <div class="el-upload__tip">
                支持上传病假证明等相关材料
              </div>
            </template>
          </el-upload>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="loading">
            提交申请
          </el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { leaveApi } from '@/api/leave'
import { userApi } from '@/api/user'

const router = useRouter()
const formRef = ref()
const loading = ref(false)
const leaveTypes = ref([])
const fileList = ref([])
const leaveRecord = ref({
  annual_leave_remaining: 0,
  sick_leave_remaining: 0
})

const uploadUrl = '/api/leaves/upload/'

const form = reactive({
  leave_type: '',
  dateRange: [],
  days: 1,
  reason: '',
  attachment: ''
})

const rules = {
  leave_type: [
    { required: true, message: '请选择假期类型', trigger: 'change' }
  ],
  dateRange: [
    { required: true, message: '请选择请假时间', trigger: 'change' }
  ],
  days: [
    { required: true, message: '请输入请假天数', trigger: 'blur' }
  ],
  reason: [
    { required: true, message: '请输入请假原因', trigger: 'blur' },
    { min: 10, message: '请假原因至少10个字符', trigger: 'blur' }
  ]
}

const calculateDays = () => {
  if (form.dateRange && form.dateRange.length === 2) {
    const start = new Date(form.dateRange[0])
    const end = new Date(form.dateRange[1])
    const diffTime = Math.abs(end - start)
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24)) + 1
    form.days = diffDays
  }
}

const handleUploadSuccess = (response) => {
  form.attachment = response.url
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

const handleSubmit = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  // 检查假期余额
  const selectedLeaveType = leaveTypes.value.find(type => type.id === form.leave_type)
  if (!selectedLeaveType) {
    ElMessage.error('请选择有效的假期类型')
    return
  }

  if (selectedLeaveType.name === '年假' && form.days > leaveRecord.value.annual_leave_remaining) {
    ElMessage.error('年假余额不足')
    return
  }

  if (selectedLeaveType.name === '病假' && form.days > leaveRecord.value.sick_leave_remaining) {
    ElMessage.error('病假余额不足')
    return
  }

  loading.value = true
  try {
    // 格式化日期为 YYYY-MM-DD 格式
    const formatDate = (date) => {
      if (!date) return null
      const d = new Date(date)
      return d.toISOString().split('T')[0]
    }

    const data = {
      leave_type: form.leave_type,
      start_date: formatDate(form.dateRange[0]),
      end_date: formatDate(form.dateRange[1]),
      days: form.days,
      reason: form.reason,
      attachment: form.attachment || ''
    }

    await leaveApi.createRequest(data)
    ElMessage.success('请假申请提交成功')
    router.push('/leave/my')
  } catch (error) {
    console.error('提交失败', error)
  } finally {
    loading.value = false
  }
}

const handleReset = () => {
  formRef.value.resetFields()
  fileList.value = []
}

const fetchLeaveTypes = async () => {
  try {
    const res = await leaveApi.getTypes()
    leaveTypes.value = res.data.results
  } catch (error) {
    console.error('获取假期类型失败', error)
  }
}

onMounted(() => {
  fetchLeaveTypes()
  fetchLeaveRecord()
})
</script>

<style lang="scss" scoped>
</style>
