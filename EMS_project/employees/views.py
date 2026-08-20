from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter
from django_filters.rest_framework import DjangoFilterBackend
from .models import Department, Employee, Attendance, LeaveRequest
from .serializers import DepartmentSerializer, EmployeeSerilaizer, AttendanceSerializer, LeaveRequestSerializer


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    serializer_class = EmployeeSerilaizer
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['department', 'designation']
    search_fields = ['designation', 'user__username']

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.groups.filter(name='HR').exists():
            return Employee.objects.all()
        return Employee.objects.filter(user=user)


class AttendanceViewSet(viewsets.ModelViewSet):
    serializer_class = AttendanceSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['date', 'employee']

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.groups.filter(name='HR').exists():
            return Attendance.objects.all()
        return Attendance.objects.filter(employee__user=user)

class LeaveRequestViewSet(viewsets.ModelViewSet):
    serializer_class = LeaveRequestSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'employee']

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.groups.filter(name='HR').exists():
            return LeaveRequest.objects.all()
        return LeaveRequest.objects.filter(employee__user=user)

    def perform_create(self, serializer):
        employee = Employee.objects.get(user=self.request.user)
        serializer.save(employee=employee)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        leave = self.get_object()
        leave.status = 'Approved'
        leave.save()
        return Response({'status' : 'Leave approved'})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        leave = self.get_object()
        leave.status = 'Rejected'
        leave.save()
        return Response({'status' : 'Leave rejected'})

    

    

    

