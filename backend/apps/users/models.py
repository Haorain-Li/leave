from django.contrib.auth.models import AbstractUser
from django.db import models


class Department(models.Model):
    name = models.CharField('部门名称', max_length=100, unique=True)
    description = models.TextField('部门描述', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '部门'
        verbose_name_plural = verbose_name
        ordering = ['name']

    def __str__(self):
        return self.name


class User(AbstractUser):
    class Role(models.TextChoices):
        EMPLOYEE = 'employee', '普通员工'
        MANAGER = 'manager', '部门经理'
        ADMIN = 'admin', '管理员'

    role = models.CharField(
        '角色',
        max_length=20,
        choices=Role.choices,
        default=Role.EMPLOYEE
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='所属部门'
    )
    phone = models.CharField('手机号码', max_length=20, blank=True)
    avatar = models.ImageField('头像', upload_to='avatars/', blank=True, null=True)
    annual_leave = models.PositiveIntegerField('年假天数', default=0)
    sick_leave = models.PositiveIntegerField('病假天数', default=0)
    manager = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='直属上级',
        related_name='subordinates'
    )

    class Meta:
        verbose_name = '用户'
        verbose_name_plural = verbose_name
        ordering = ['-date_joined']

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'

    @property
    def is_manager(self):
        return self.role in [self.Role.MANAGER, self.Role.ADMIN]


class AnnualLeaveRecord(models.Model):
    """年度假期记录"""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='annual_leave_records',
        verbose_name='用户'
    )
    year = models.IntegerField('年份')
    annual_leave_total = models.PositiveIntegerField('年假总数', default=15)
    annual_leave_used = models.PositiveIntegerField('已使用年假', default=0)
    sick_leave_total = models.PositiveIntegerField('病假总数', default=10)
    sick_leave_used = models.PositiveIntegerField('已使用病假', default=0)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '年度假期记录'
        verbose_name_plural = verbose_name
        unique_together = ['user', 'year']
        ordering = ['-year']

    def __str__(self):
        return f'{self.user.username} - {self.year}年'

    @property
    def annual_leave_remaining(self):
        """剩余年假"""
        return max(0, self.annual_leave_total - self.annual_leave_used)

    @property
    def sick_leave_remaining(self):
        """剩余病假"""
        return max(0, self.sick_leave_total - self.sick_leave_used)
