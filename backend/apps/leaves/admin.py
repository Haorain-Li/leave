from django.contrib import admin
from .models import LeaveType, LeaveRequest


@admin.register(LeaveType)
class LeaveTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name']


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = [
        'applicant', 'leave_type', 'start_date', 'end_date',
        'days', 'status', 'current_approver', 'created_at'
    ]
    list_filter = ['status', 'leave_type', 'created_at']
    search_fields = ['applicant__username', 'reason']
    date_hierarchy = 'created_at'
    raw_id_fields = ['applicant', 'current_approver']
