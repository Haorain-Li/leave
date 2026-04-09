from django.contrib import admin
from .models import ApprovalRecord, ApprovalNotification


@admin.register(ApprovalRecord)
class ApprovalRecordAdmin(admin.ModelAdmin):
    list_display = ['leave_request', 'approver', 'action', 'created_at']
    list_filter = ['action', 'created_at']
    search_fields = ['approver__username', 'comment']
    raw_id_fields = ['leave_request', 'approver']


@admin.register(ApprovalNotification)
class ApprovalNotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'type', 'title', 'is_read', 'created_at']
    list_filter = ['type', 'is_read', 'created_at']
    search_fields = ['user__username', 'title', 'content']
    raw_id_fields = ['user', 'leave_request']
