#!/usr/bin/env python
import os
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'leave_management.settings')
django.setup()

from apps.users.models import User, Department
from apps.leaves.models import LeaveType, LeaveRequest
from django.utils import timezone
import random

print("开始创建测试数据...")

# 创建部门
departments = [
    {'name': '技术部', 'description': '负责公司技术开发'}, 
    {'name': '市场部', 'description': '负责公司市场推广'}, 
    {'name': '人力资源部', 'description': '负责人力资源管理'}, 
    {'name': '财务部', 'description': '负责公司财务管理'}
]

department_objects = {}
for dept_data in departments:
    dept, created = Department.objects.get_or_create(
        name=dept_data['name'],
        defaults=dept_data
    )
    department_objects[dept_data['name']] = dept
    if created:
        print(f"创建部门: {dept.name}")
    else:
        print(f"部门已存在: {dept.name}")

# 创建用户
users = [
    # 管理员
    {'username': 'test03', 'password': 'hndx1234', 'email': 'test03@example.com', 'role': 'admin', 'department': None, 'is_staff': True, 'is_superuser': True},
    # 技术部
    {'username': 'tech_manager', 'password': '123456', 'email': 'tech_manager@example.com', 'role': User.Role.MANAGER, 'department': department_objects['技术部']},
    {'username': 'tech_employee1', 'password': '123456', 'email': 'tech_employee1@example.com', 'role': User.Role.EMPLOYEE, 'department': department_objects['技术部']},
    {'username': 'tech_employee2', 'password': '123456', 'email': 'tech_employee2@example.com', 'role': User.Role.EMPLOYEE, 'department': department_objects['技术部']},
    # 市场部
    {'username': 'market_manager', 'password': '123456', 'email': 'market_manager@example.com', 'role': User.Role.MANAGER, 'department': department_objects['市场部']},
    {'username': 'market_employee1', 'password': '123456', 'email': 'market_employee1@example.com', 'role': User.Role.EMPLOYEE, 'department': department_objects['市场部']},
    # 人力资源部
    {'username': 'hr_manager', 'password': '123456', 'email': 'hr_manager@example.com', 'role': User.Role.MANAGER, 'department': department_objects['人力资源部']},
    {'username': 'hr_employee1', 'password': '123456', 'email': 'hr_employee1@example.com', 'role': User.Role.EMPLOYEE, 'department': department_objects['人力资源部']},
    # 财务部
    {'username': 'finance_manager', 'password': '123456', 'email': 'finance_manager@example.com', 'role': User.Role.MANAGER, 'department': department_objects['财务部']},
    {'username': 'finance_employee1', 'password': '123456', 'email': 'finance_employee1@example.com', 'role': User.Role.EMPLOYEE, 'department': department_objects['财务部']},
]

user_objects = {}
for user_data in users:
    # 检查用户是否存在
    existing_user = User.objects.filter(username=user_data['username']).first()
    if existing_user:
        print(f"用户已存在: {user_data['username']}")
        user_objects[user_data['username']] = existing_user
    else:
        # 创建用户
        user = User.objects.create_user(
            username=user_data['username'],
            password=user_data['password'],
            email=user_data['email'],
            role=user_data['role'],
            department=user_data.get('department'),
            is_staff=user_data.get('is_staff', False),
            is_superuser=user_data.get('is_superuser', False)
        )
        user_objects[user_data['username']] = user
        print(f"创建用户: {user.username} ({user.get_role_display()})")

# 设置部门经理
for dept_name, dept in department_objects.items():
    manager_username = f"{dept_name[:2].lower()}_manager"
    if manager_username in user_objects:
        # 设置部门内员工的直属上级为部门经理
        employees = User.objects.filter(department=dept, role=User.Role.EMPLOYEE)
        for employee in employees:
            if employee.manager is None:
                employee.manager = user_objects[manager_username]
                employee.save()
                print(f"设置 {employee.username} 的直属上级为 {manager_username}")

# 创建一些测试请假申请
leave_types = LeaveType.objects.filter(is_active=True)
if leave_types.exists():
    # 为每个员工创建一个请假申请
    for username, user in user_objects.items():
        if user.role == User.Role.EMPLOYEE:
            # 随机选择一个假期类型
            leave_type = random.choice(leave_types)
            # 创建请假申请
            start_date = timezone.now().date()
            end_date = start_date + timezone.timedelta(days=2)
            
            leave_request, created = LeaveRequest.objects.get_or_create(
                applicant=user,
                leave_type=leave_type,
                start_date=start_date,
                end_date=end_date,
                days=2,
                reason=f"测试请假申请 - {leave_type.name}",
                status=LeaveRequest.Status.PENDING
            )
            
            if created:
                # 自动设置审批人
                if user.department:
                    department_manager = User.objects.filter(
                        department=user.department,
                        role=User.Role.MANAGER
                    ).first()
                    if department_manager:
                        leave_request.current_approver = department_manager
                        leave_request.save()
                        print(f"为 {user.username} 创建请假申请，审批人为 {department_manager.username}")
            else:
                print(f"请假申请已存在: {user.username} - {leave_type.name}")

print("\n测试数据创建完成！")
