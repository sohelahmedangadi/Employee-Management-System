from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import (
    DepartmentViewSet, EmployeeViewSet, AttendanceViewSet, LeaveRequestViewSet,
    login_view, logout_view, dashboard_view, employee_list_view,
    employee_detail_view, department_list_view, attendance_view, leave_list_view,
)

# API routes (JWT)
router = DefaultRouter()
router.register('departments', DepartmentViewSet)
router.register('employees', EmployeeViewSet, basename='employee')
router.register('attendance', AttendanceViewSet, basename='attendance')
router.register('leaves', LeaveRequestViewSet, basename='leave')

# Template views (session auth)
urlpatterns = [
    path('', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('employees/', employee_list_view, name='employee_list'),
    path('employees/<int:pk>/', employee_detail_view, name='employee_detail'),
    path('departments/', department_list_view, name='department_list'),
    path('attendance/', attendance_view, name='attendance'),
    path('leaves/', leave_list_view, name='leave_list'),
]
