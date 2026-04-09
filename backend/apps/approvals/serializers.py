from rest_framework import serializers
from .models import ApprovalRecord, ApprovalNotification


class LeaveRequestNestedSerializer(serializers.Serializer):
    applicant_name = serializers.CharField(source='applicant.username', read_only=True)
    leave_type_name = serializers.CharField(source='leave_type.name', read_only=True)


class ApprovalRecordSerializer(serializers.ModelSerializer):
    approver_name = serializers.CharField(source='approver.username', read_only=True)
    action_display = serializers.CharField(source='get_action_display', read_only=True)
    leave_request = LeaveRequestNestedSerializer(read_only=True)

    class Meta:
        model = ApprovalRecord
        fields = [
            'id', 'leave_request', 'approver', 'approver_name',
            'action', 'action_display', 'comment', 'created_at'
        ]
        read_only_fields = ['approver', 'created_at']


class ApprovalActionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=ApprovalRecord.Action.choices)
    comment = serializers.CharField(required=False, allow_blank=True)


class ApprovalNotificationSerializer(serializers.ModelSerializer):
    type_display = serializers.CharField(source='get_type_display', read_only=True)

    class Meta:
        model = ApprovalNotification
        fields = [
            'id', 'type', 'type_display', 'title', 'content',
            'leave_request', 'is_read', 'created_at'
        ]
        read_only_fields = ['created_at']
