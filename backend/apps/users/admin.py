from django.contrib import admin
from .models import User, Department, AnnualLeaveRecord


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'created_at']
    search_fields = ['name']


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'role', 'department', 'is_active', 'date_joined']
    list_filter = ['role', 'department', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    fieldsets = (
        ('基本信息', {
            'fields': ('username', 'password', 'email', 'first_name', 'last_name')
        }),
        ('权限信息', {
            'fields': ('role', 'department', 'manager', 'is_active', 'is_staff', 'is_superuser')
        }),
        ('假期信息', {
            'fields': ('annual_leave', 'sick_leave')
        }),
        ('其他信息', {
            'fields': ('phone', 'avatar')
        }),
    )


@admin.register(AnnualLeaveRecord)
class AnnualLeaveRecordAdmin(admin.ModelAdmin):
    list_display = ['user', 'year', 'annual_leave_total', 'annual_leave_used', 'annual_leave_remaining', 'sick_leave_total', 'sick_leave_used', 'sick_leave_remaining']
    list_filter = ['year', 'user__department']
    search_fields = ['user__username', 'user__email']
    fieldsets = (
        ('基本信息', {
            'fields': ('user', 'year')
        }),
        ('年假信息', {
            'fields': ('annual_leave_total', 'annual_leave_used')
        }),
        ('病假信息', {
            'fields': ('sick_leave_total', 'sick_leave_used')
        }),
    )
