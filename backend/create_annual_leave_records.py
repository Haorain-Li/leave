#!/usr/bin/env python
"""为所有用户创建年度假期记录"""
import datetime
import os
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 设置Django设置模块
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'leave_management.settings')

# 初始化Django
import django
django.setup()

from apps.users.models import User, AnnualLeaveRecord


def main(year=None):
    if year is None:
        year = datetime.datetime.now().year
    print(f'开始为所有用户创建{year}年假期记录...')

    # 获取所有用户
    users = User.objects.all()
    created_count = 0

    for user in users:
        # 检查是否已存在该年份的记录
        existing_record = AnnualLeaveRecord.objects.filter(user=user, year=year).first()
        if not existing_record:
            # 创建新的年度假期记录
            AnnualLeaveRecord.objects.create(
                user=user,
                year=year,
                annual_leave_total=15,  # 默认年假15天
                annual_leave_used=0,
                sick_leave_total=10,    # 默认病假10天
                sick_leave_used=0
            )
            created_count += 1
            print(f'为用户 {user.username} 创建了{year}年假期记录')
        else:
            print(f'用户 {user.username} 已存在{year}年假期记录，跳过')

    print(f'完成！共创建了 {created_count} 条假期记录')


if __name__ == '__main__':
    # 解析命令行参数
    import argparse
    parser = argparse.ArgumentParser(description='为所有用户创建年度假期记录')
    parser.add_argument('--year', type=int, default=datetime.datetime.now().year,
                      help='年份，默认为当前年份')
    args = parser.parse_args()
    main(args.year)

