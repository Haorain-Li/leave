from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from apps.leaves.models import LeaveRequest
from .models import ApprovalRecord, ApprovalNotification
from .serializers import (
    ApprovalRecordSerializer,
    ApprovalActionSerializer,
    ApprovalNotificationSerializer
)


class ApprovalRecordViewSet(viewsets.ModelViewSet):
    queryset = ApprovalRecord.objects.all()
    serializer_class = ApprovalRecordSerializer

    def get_queryset(self):
        return super().get_queryset().filter(
            approver=self.request.user
        ).order_by('-created_at')

    def create(self, request, *args, **kwargs):
        serializer = ApprovalActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        leave_request_id = request.data.get('leave_request')
        leave_request = get_object_or_404(LeaveRequest, pk=leave_request_id)

        if not leave_request.can_approve(request.user):
            return Response(
                {'error': '您无权审批此申请'},
                status=status.HTTP_403_FORBIDDEN
            )

        record = ApprovalRecord.objects.create(
            leave_request=leave_request,
            approver=request.user,
            action=serializer.validated_data['action'],
            comment=serializer.validated_data.get('comment', '')
        )

        ApprovalNotification.objects.create(
            user=leave_request.applicant,
            type=self._get_notification_type(record.action),
            title=f'您的请假申请已被{record.get_action_display()}',
            content=f'审批人：{request.user.username}\n审批意见：{record.comment}',
            leave_request=leave_request
        )

        return Response(
            ApprovalRecordSerializer(record).data,
            status=status.HTTP_201_CREATED
        )

    def _get_notification_type(self, action):
        mapping = {
            ApprovalRecord.Action.APPROVE: ApprovalNotification.Type.APPROVED,
            ApprovalRecord.Action.REJECT: ApprovalNotification.Type.REJECTED,
            ApprovalRecord.Action.RETURN: ApprovalNotification.Type.REJECTED,
        }
        return mapping.get(action, ApprovalNotification.Type.REJECTED)


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ApprovalNotification.objects.all()
    serializer_class = ApprovalNotificationSerializer

    def get_queryset(self):
        return super().get_queryset().filter(
            user=self.request.user
        ).order_by('-created_at')

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response(self.get_serializer(notification).data)

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        self.get_queryset().update(is_read=True)
        return Response({'message': '全部标记为已读'})

    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        count = self.get_queryset().filter(is_read=False).count()
        return Response({'count': count})
