from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL


class LeaveType(models.Model):
    name = models.CharField('假期类型', max_length=50, unique=True)
    description = models.TextField('描述', blank=True)
    is_active = models.BooleanField('是否启用', default=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '假期类型'
        verbose_name_plural = verbose_name
        ordering = ['name']

    def __str__(self):
        return self.name


class LeaveRequest(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', '草稿'
        PENDING = 'pending', '待审批'
        APPROVED = 'approved', '已批准'
        REJECTED = 'rejected', '已拒绝'
        CANCELLED = 'cancelled', '已取消'

    applicant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='leave_requests', verbose_name='申请人')
    leave_type = models.ForeignKey(LeaveType, on_delete=models.PROTECT, verbose_name='假期类型')
    start_date = models.DateField('开始日期')
    end_date = models.DateField('结束日期')
    days = models.DecimalField('请假天数', max_digits=3, decimal_places=1)
    reason = models.TextField('请假原因')
    status = models.CharField('状态', max_length=20, choices=Status.choices, default=Status.DRAFT)
    current_approver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approving_requests', verbose_name='当前审批人')
    attachment = models.FileField('附件', upload_to='leave_attachments/', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '请假申请'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.applicant.username} - {self.leave_type.name} ({self.start_date} to {self.end_date})'

    def can_approve(self, user):
        return self.current_approver == user

    def update_leave_record(self):
        """更新用户的年度假期记录"""
        from apps.users.models import AnnualLeaveRecord
        import datetime
        
        year = self.start_date.year
        record, created = AnnualLeaveRecord.objects.get_or_create(
            user=self.applicant,
            year=year,
            defaults={
                'annual_leave_total': 15,
                'annual_leave_used': 0,
                'sick_leave_total': 10,
                'sick_leave_used': 0
            }
        )
        
        # 根据假期类型更新相应的使用天数
        if self.leave_type.name == '年假':
            record.annual_leave_used += float(self.days)
        elif self.leave_type.name == '病假':
            record.sick_leave_used += float(self.days)
        
        record.save()


class ApprovalHistory(models.Model):
    leave_request = models.ForeignKey(LeaveRequest, on_delete=models.CASCADE, related_name='approval_histories', verbose_name='请假申请')
    approver = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='审批人')
    old_status = models.CharField('原状态', max_length=20, choices=LeaveRequest.Status.choices)
    new_status = models.CharField('新状态', max_length=20, choices=LeaveRequest.Status.choices)
    comment = models.TextField('审批意见', blank=True)
    created_at = models.DateTimeField('审批时间', auto_now_add=True)

    class Meta:
        verbose_name = '审批历史'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.approver.username} - {self.old_status} → {self.new_status}'


