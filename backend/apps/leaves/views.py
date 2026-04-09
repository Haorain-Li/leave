from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.db.models import Q
from apps.users.models import User
from apps.users.authentication import CsrfExemptSessionAuthentication
from .models import LeaveType, LeaveRequest, ApprovalHistory
from apps.approvals.models import ApprovalRecord
from .serializers import (
    LeaveTypeSerializer,
    LeaveRequestSerializer,
    LeaveRequestCreateSerializer
)


class LeaveTypeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = LeaveType.objects.filter(is_active=True)
    serializer_class = LeaveTypeSerializer
    permission_classes = [AllowAny]


from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator


class LeaveRequestViewSet(viewsets.ModelViewSet):
    queryset = LeaveRequest.objects.all()
    serializer_class = LeaveRequestSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [CsrfExemptSessionAuthentication]
    
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def get_queryset(self):
        user = self.request.user
        queryset = super().get_queryset()

        if user.role == User.Role.EMPLOYEE:
            queryset = queryset.filter(applicant=user)
        elif user.role == User.Role.MANAGER:
            # 经理可以看到自己的申请和本部门员工的申请
            department_users = User.objects.filter(department=user.department)
            queryset = queryset.filter(
                Q(applicant__in=department_users) | Q(current_approver=user)
            )

        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        start_date = self.request.query_params.get('start_date')
        if start_date:
            queryset = queryset.filter(start_date__gte=start_date)

        end_date = self.request.query_params.get('end_date')
        if end_date:
            queryset = queryset.filter(end_date__lte=end_date)

        return queryset.order_by('-created_at')

    def get_serializer_class(self):
        if self.action == 'create':
            return LeaveRequestCreateSerializer
        return LeaveRequestSerializer

    @method_decorator(csrf_exempt)
    def create(self, request, *args, **kwargs):
        # 打印请求数据
        print(f"请求数据: {request.data}")
        
        serializer = self.get_serializer(data=request.data, context={'request': request})
        
        # 验证数据
        if not serializer.is_valid():
            print(f"验证错误: {serializer.errors}")
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def perform_create(self, serializer):
        # 直接保存，serializer会自动设置applicant
        leave_request = serializer.save()
        # 自动设置当前审批人为部门经理
        if leave_request.applicant and leave_request.applicant.department:
            # 查找部门经理
            department_manager = User.objects.filter(
                department=leave_request.applicant.department,
                role=User.Role.MANAGER
            ).first()
            if department_manager:
                leave_request.current_approver = department_manager
        leave_request.status = LeaveRequest.Status.PENDING
        leave_request.save()

    @action(detail=True, methods=['post'])
    @method_decorator(csrf_exempt)
    def submit(self, request, pk=None):
        leave_request = self.get_object()
        if leave_request.status != LeaveRequest.Status.DRAFT:
            return Response(
                {'error': '只有草稿状态的申请可以提交'},
                status=status.HTTP_400_BAD_REQUEST
            )
        # 自动设置当前审批人为部门经理
        if leave_request.applicant.department:
            department_manager = User.objects.filter(
                department=leave_request.applicant.department,
                role=User.Role.MANAGER
            ).first()
            if department_manager:
                leave_request.current_approver = department_manager
        leave_request.status = LeaveRequest.Status.PENDING
        leave_request.save()
        return Response(self.get_serializer(leave_request).data)

    @action(detail=True, methods=['post'])
    @method_decorator(csrf_exempt)
    def approve(self, request, pk=None):
        leave_request = self.get_object()
        if not leave_request.can_approve(request.user):
            return Response(
                {'error': '您没有权限审批此申请'},
                status=status.HTTP_403_FORBIDDEN
            )
        old_status = leave_request.status
        leave_request.status = LeaveRequest.Status.APPROVED
        leave_request.save()
        
        # 更新用户的年度假期记录
        leave_request.update_leave_record()
        
        # 创建审批历史记录
        ApprovalHistory.objects.create(
            leave_request=leave_request,
            approver=request.user,
            old_status=old_status,
            new_status=LeaveRequest.Status.APPROVED,
            comment=request.data.get('comment', '')
        )
        
        # 创建审批记录（用于前端显示）
        ApprovalRecord.objects.create(
            leave_request=leave_request,
            approver=request.user,
            action=ApprovalRecord.Action.APPROVE,
            comment=request.data.get('comment', '')
        )
        
        return Response(self.get_serializer(leave_request).data)

    @action(detail=True, methods=['post'])
    @method_decorator(csrf_exempt)
    def reject(self, request, pk=None):
        leave_request = self.get_object()
        if not leave_request.can_approve(request.user):
            return Response(
                {'error': '您没有权限审批此申请'},
                status=status.HTTP_403_FORBIDDEN
            )
        old_status = leave_request.status
        leave_request.status = LeaveRequest.Status.REJECTED
        leave_request.save()
        
        # 创建审批历史记录
        ApprovalHistory.objects.create(
            leave_request=leave_request,
            approver=request.user,
            old_status=old_status,
            new_status=LeaveRequest.Status.REJECTED,
            comment=request.data.get('comment', '')
        )
        
        # 创建审批记录（用于前端显示）
        ApprovalRecord.objects.create(
            leave_request=leave_request,
            approver=request.user,
            action=ApprovalRecord.Action.REJECT,
            comment=request.data.get('comment', '')
        )
        
        return Response(self.get_serializer(leave_request).data)

    @action(detail=True, methods=['post'])
    @method_decorator(csrf_exempt)
    def cancel(self, request, pk=None):
        leave_request = self.get_object()
        if leave_request.applicant != request.user:
            return Response(
                {'error': '只有申请人可以取消申请'},
                status=status.HTTP_403_FORBIDDEN
            )
        if leave_request.status not in [
            LeaveRequest.Status.DRAFT,
            LeaveRequest.Status.PENDING
        ]:
            return Response(
                {'error': '当前状态无法取消'},
                status=status.HTTP_400_BAD_REQUEST
            )
        leave_request.status = LeaveRequest.Status.CANCELLED
        leave_request.save()
        return Response(self.get_serializer(leave_request).data)

    @action(detail=False, methods=['get'])
    def my_requests(self, request):
        queryset = LeaveRequest.objects.filter(applicant=request.user)
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    @action(detail=False, methods=['get'])
    def pending_approval(self, request):
        if not request.user.is_manager:
            return Response(
                {'error': '只有经理可以查看待审批列表'},
                status=status.HTTP_403_FORBIDDEN
            )
        queryset = LeaveRequest.objects.filter(
            current_approver=request.user,
            status=LeaveRequest.Status.PENDING
        )
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    @action(detail=False, methods=['get'])
    def department_requests(self, request):
        if not request.user.is_manager:
            return Response(
                {'error': '只有经理可以查看部门申请'},
                status=status.HTTP_403_FORBIDDEN
            )
        department_users = User.objects.filter(department=request.user.department)
        queryset = LeaveRequest.objects.filter(applicant__in=department_users)
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    @action(detail=False, methods=['post'])
    @method_decorator(csrf_exempt)
    def upload(self, request):
        """处理文件上传"""
        if 'file' not in request.FILES:
            return Response(
                {'error': '请选择要上传的文件'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        file = request.FILES['file']
        
        # 创建文件上传记录
        from apps.files.models import FileUpload
        file_upload = FileUpload.objects.create(
            user=request.user,
            file=file,
            filename=file.name,
            content_type=file.content_type or 'application/octet-stream',
            size=file.size
        )
        
        # 构建文件URL
        file_url = file_upload.file.url
        
        return Response({
            'url': file_url
        })

    @action(detail=False, methods=['get'])
    def team_requests(self, request):
        """获取团队请假请求，支持按部门过滤"""
        department_id = request.query_params.get('department')
        
        # 显示待审批和已批准的请假请求
        queryset = LeaveRequest.objects.filter(
            status__in=[LeaveRequest.Status.PENDING, LeaveRequest.Status.APPROVED]
        )
        
        # 默认只返回当前用户所在部门的请假请求
        if not department_id and request.user.department:
            department_users = User.objects.filter(department=request.user.department)
            queryset = queryset.filter(applicant__in=department_users)
        elif department_id:
            department_users = User.objects.filter(department_id=department_id)
            queryset = queryset.filter(applicant__in=department_users)
        
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)
