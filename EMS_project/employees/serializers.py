from rest_framework import serializers
from .models import Department, Employee, Attendance, LeaveRequest

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = '__all__'  


class EmployeeSerilaizer(serializers.ModelSerializer):
    user = serializers.CharField(source='user.username', read_only=True)
    department = serializers.CharField(source='department.name', read_only=True)

    class Meta:
        model = Employee
        fields = '__all__'

class AttendanceSerializer(serializers.ModelSerializer):
    employee = serializers.CharField(source='employee.user.username', read_only=True)

    class Meta:
        model = Attendance
        fields = '__all__'

class LeaveRequestSerializer(serializers.ModelSerializer):
    employee = serializers.CharField(source='employee.user.username', read_only=True)\
    
    class Meta:
        model = LeaveRequest
        fields = '__all__'
        read_only_fields = ['status', 'employee']