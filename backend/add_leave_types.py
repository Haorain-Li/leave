#!/usr/bin/env python
import os
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'leave_management.settings')
django.setup()

from apps.leaves.models import LeaveType

# 假期类型数据
leave_types = [
    {'name': '年假', 'code': 'annual', 'max_days': 5, 'is_paid': True, 'require_attachment': False},
    {'name': '病假', 'code': 'sick', 'max_days': 0, 'is_paid': True, 'require_attachment': True},
    {'name': '事假', 'code': 'personal', 'max_days': 0, 'is_paid': False, 'require_attachment': False},
    {'name': '产假', 'code': 'maternity', 'max_days': 98, 'is_paid': True, 'require_attachment': True},
    {'name': '陪产假', 'code': 'paternity', 'max_days': 15, 'is_paid': True, 'require_attachment': True},
    {'name': '婚假', 'code': 'marriage', 'max_days': 3, 'is_paid': True, 'require_attachment': True},
    {'name': '丧假', 'code': 'bereavement', 'max_days': 3, 'is_paid': True, 'require_attachment': True},
]

for leave_type_data in leave_types:
    try:
        leave_type, created = LeaveType.objects.get_or_create(
            code=leave_type_data['code'],
            defaults=leave_type_data
        )
        if created:
            print(f"Created leave type: {leave_type.name}")
        else:
            print(f"Leave type already exists: {leave_type.name}")
    except Exception as e:
        print(f"Error creating leave type {leave_type_data['name']}: {e}")

print("\nLeave types added successfully!")
