#!/usr/bin/env python
import os
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'leave_management.settings')
django.setup()

from django.contrib.auth import authenticate
from apps.users.models import User

# 测试用户认证
username = 'tech_employee1'
password = '123456'

user = authenticate(username=username, password=password)
if user:
    print(f"认证成功: {user.username}")
else:
    print("认证失败")

# 检查用户密码
user_obj = User.objects.filter(username=username).first()
if user_obj:
    print(f"用户存在: {user_obj.username}")
    print(f"密码是否正确: {user_obj.check_password(password)}")
else:
    print("用户不存在")
