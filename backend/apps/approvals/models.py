from django.db import models
from django.conf import settings
from apps.leaves.models import LeaveRequest


class ApprovalRecord(models.Model):
    class Action(models.TextChoices):
        APPROVE = 'approve', '通过'
        REJECT = 'reject', '拒绝'
        RETURN = 'return', '退回'

    leave_request = models.ForeignKey(
        LeaveRequest,
        on_delete=models.CASCADE,
        related_name='approval_records',
        verbose_name='请假申请'
    )
    approver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='审批人'
    )
    action = models.CharField(
        '操作',
        max_length=20,
        choices=Action.choices
    )
    comment = models.TextField('审批意见', blank=True)
    created_at = models.DateTimeField('审批时间', auto_now_add=True)

    class Meta:
        verbose_name = '审批记录'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.approver.username} {self.get_action_display()} {self.leave_request}'

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        leave = self.leave_request
        if self.action == self.Action.APPROVE:
            leave.status = LeaveRequest.Status.APPROVED
            leave.current_approver = None
        elif self.action == self.Action.REJECT:
            leave.status = LeaveRequest.Status.REJECTED
            leave.current_approver = None
        elif self.action == self.Action.RETURN:
            leave.status = LeaveRequest.Status.DRAFT
            leave.current_approver = None
        leave.save()


class ApprovalNotification(models.Model):
    class Type(models.TextChoices):
        NEW_REQUEST = 'new_request', '新申请'
        APPROVED = 'approved', '已通过'
        REJECTED = 'rejected', '已拒绝'
        CANCELLED = 'cancelled', '已取消'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='接收用户'
    )
    type = models.CharField(
        '通知类型',
        max_length=20,
        choices=Type.choices
    )
    title = models.CharField('标题', max_length=200)
    content = models.TextField('内容')
    leave_request = models.ForeignKey(
        LeaveRequest,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='相关申请'
    )
    is_read = models.BooleanField('是否已读', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '审批通知'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.title}'
