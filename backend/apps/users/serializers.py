from rest_framework import serializers
from .models import User, Department, AnnualLeaveRecord


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ['id', 'name', 'description', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class UserSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)
    manager_name = serializers.CharField(source='manager.username', read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'role', 'department', 'department_name', 'phone', 'avatar',
            'annual_leave', 'sick_leave', 'manager', 'manager_name',
            'is_active', 'date_joined'
        ]
        read_only_fields = ['date_joined']
        extra_kwargs = {
            'password': {'write_only': True}
        }


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})
    password2 = serializers.CharField(write_only=True, required=True, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'password2',
            'first_name', 'last_name', 'role', 'department',
            'phone', 'annual_leave', 'sick_leave', 'manager'
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({'password': '两次密码不一致'})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **validated_data)
        return user


class AnnualLeaveRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnnualLeaveRecord
        fields = ['id', 'year', 'annual_leave_total', 'annual_leave_used', 'annual_leave_remaining', 'sick_leave_total', 'sick_leave_used', 'sick_leave_remaining']
        read_only_fields = ['id', 'user', 'annual_leave_remaining', 'sick_leave_remaining']
