from rest_framework import serializers
from .models import LeaveType, LeaveRequest, ApprovalHistory


class DateField(serializers.DateField):
    def to_internal_value(self, value):
        if isinstance(value, str) and 'T' in value:
            # 处理前端发送的 ISO 格式日期
            value = value.split('T')[0]
        return super().to_internal_value(value)


class LeaveTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeaveType
        fields = [
            'id', 'name', 'description', 'is_active', 'created_at', 'updated_at'
        ]


class ApprovalHistorySerializer(serializers.ModelSerializer):
    approver_name = serializers.CharField(source='approver.username', read_only=True)
    old_status_display = serializers.CharField(source='get_old_status_display', read_only=True)
    new_status_display = serializers.CharField(source='get_new_status_display', read_only=True)

    class Meta:
        model = ApprovalHistory
        fields = [
            'id', 'leave_request', 'approver', 'approver_name',
            'old_status', 'old_status_display', 'new_status', 'new_status_display',
            'comment', 'created_at'
        ]
        read_only_fields = ['leave_request', 'approver', 'created_at']


class LeaveRequestSerializer(serializers.ModelSerializer):
    applicant_name = serializers.CharField(source='applicant.username', read_only=True)
    applicant_role = serializers.CharField(source='applicant.role', read_only=True)
    department_name = serializers.CharField(source='applicant.department.name', read_only=True)
    leave_type_name = serializers.CharField(source='leave_type.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    current_approver_name = serializers.CharField(
        source='current_approver.username',
        read_only=True,
        allow_null=True
    )
    approval_histories = ApprovalHistorySerializer(many=True, read_only=True)

    class Meta:
        model = LeaveRequest
        fields = [
            'id', 'applicant', 'applicant_name', 'applicant_role', 'department_name',
            'leave_type', 'leave_type_name', 'start_date', 'end_date', 'days', 'reason', 'attachment',
            'status', 'status_display', 'current_approver', 'current_approver_name',
            'approval_histories', 'created_at', 'updated_at'
        ]
        read_only_fields = ['applicant', 'status', 'current_approver', 'created_at', 'updated_at']


class LeaveRequestCreateSerializer(serializers.ModelSerializer):
    # 自定义日期字段处理
    start_date = DateField()
    end_date = DateField()
    # 自定义attachment字段处理
    attachment = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    
    class Meta:
        model = LeaveRequest
        fields = [
            'leave_type', 'start_date', 'end_date', 'days', 'reason', 'attachment'
        ]

    def validate(self, attrs):
        # 验证开始日期和结束日期
        if 'start_date' in attrs and 'end_date' in attrs:
            if attrs['start_date'] > attrs['end_date']:
                raise serializers.ValidationError({'end_date': '结束日期不能早于开始日期'})
        
        # 验证请假天数
        if 'days' in attrs:
            if attrs['days'] <= 0:
                raise serializers.ValidationError({'days': '请假天数必须大于0'})
        
        # 处理附件字段
        if 'attachment' in attrs:
            if attrs['attachment'] == '' or attrs['attachment'] is None:
                attrs['attachment'] = None
        
        return attrs

    def create(self, validated_data):
        # 确保applicant字段被设置
        if 'applicant' not in validated_data:
            if 'request' in self.context:
                validated_data['applicant'] = self.context['request'].user
            else:
                raise serializers.ValidationError({'error': '无法获取申请人信息'})
        
        # 处理附件字段
        if 'attachment' in validated_data:
            if validated_data['attachment'] == '' or validated_data['attachment'] is None:
                validated_data['attachment'] = None
        
        return super().create(validated_data)
