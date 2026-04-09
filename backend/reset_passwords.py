#!/usr/bin/env python
import os
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'leave_management.settings')
django.setup()

from apps.users.models import User

# 重置所有测试用户的密码
users = [
    'admin', 'tech_manager', 'tech_employee1', 'tech_employee2',
    'market_manager', 'market_employee1', 'hr_manager', 'hr_employee1',
    'finance_manager', 'finance_employee1'
]

password = '123456'

for username in users:
    user = User.objects.filter(username=username).first()
    if user:
        user.set_password(password)
        user.save()
        print(f"重置密码成功: {username}")
    else:
        print(f"用户不存在: {username}")

print("\n密码重置完成！所有测试用户的密码都是: 123456")
