from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from django_filters.rest_framework import DjangoFilterBackend
from .models import Department, Employee, Attendance, LeaveRequest
from .serializers import DepartmentSerializer, EmployeeSerilaizer, AttendanceSerializer, LeaveRequestSerializer


# ─── Template Views (Session Auth) ──────────────────────────────────────────

def login_view(request):
    """Login page — redirects to dashboard if already authenticated."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'employees/login.html')


def logout_view(request):
    """Log out and redirect to login."""
    logout(request)
    return redirect('login')


@login_required(login_url='login')
def dashboard_view(request):
    """Main dashboard with summary stats."""
    user = request.user
    is_hr = user.is_superuser or user.groups.filter(name='HR').exists()

    total_employees = Employee.objects.count()
    total_departments = Department.objects.count()
    pending_leaves = LeaveRequest.objects.filter(status='Pending').count()
    today = timezone.now().date()
    today_attendance = Attendance.objects.filter(date=today).count()

    # Recent leave requests
    if is_hr:
        recent_leaves = LeaveRequest.objects.select_related('employee__user').order_by('-applied_on')[:10]
    else:
        recent_leaves = LeaveRequest.objects.filter(
            employee__user=user
        ).select_related('employee__user').order_by('-applied_on')[:10]

    context = {
        'total_employees': total_employees,
        'total_departments': total_departments,
        'pending_leaves': pending_leaves,
        'today_attendance': today_attendance,
        'recent_leaves': recent_leaves,
        'is_hr': is_hr,
    }
    return render(request, 'employees/dashboard.html', context)


@login_required(login_url='login')
def employee_list_view(request):
    """List all employees (HR sees all, regular sees only self)."""
    user = request.user
    is_hr = user.is_superuser or user.groups.filter(name='HR').exists()
    search = request.GET.get('search', '')

    if is_hr:
        employees = Employee.objects.select_related('user', 'department').all()
    else:
        employees = Employee.objects.select_related('user', 'department').filter(user=user)

    if search:
        employees = employees.filter(
            user__username__icontains=search
        ) | employees.filter(
            designation__icontains=search
        )

    context = {
        'employees': employees,
        'is_hr': is_hr,
        'search': search,
    }
    return render(request, 'employees/employee_list.html', context)


@login_required(login_url='login')
def employee_detail_view(request, pk):
    """View a single employee's profile, attendance, and leaves."""
    user = request.user
    is_hr = user.is_superuser or user.groups.filter(name='HR').exists()
    employee = get_object_or_404(Employee.objects.select_related('user', 'department'), pk=pk)

    # Only HR or the employee themselves can view
    if not is_hr and employee.user != user:
        return redirect('employee_list')

    attendance_records = Attendance.objects.filter(employee=employee).order_by('-date')[:30]
    leave_requests = LeaveRequest.objects.filter(employee=employee).order_by('-applied_on')[:20]

    context = {
        'employee': employee,
        'attendance_records': attendance_records,
        'leave_requests': leave_requests,
        'is_hr': is_hr,
    }
    return render(request, 'employees/employee_detail.html', context)


@login_required(login_url='login')
def department_list_view(request):
    """List all departments with employee counts."""
    departments = Department.objects.all()
    dept_data = []
    for dept in departments:
        count = Employee.objects.filter(department=dept).count()
        dept_data.append({'department': dept, 'employee_count': count})

    context = {
        'dept_data': dept_data,
        'is_hr': request.user.is_superuser or request.user.groups.filter(name='HR').exists(),
    }
    return render(request, 'employees/department_list.html', context)


@login_required(login_url='login')
def attendance_view(request):
    """Attendance page — view records and check in/out."""
    user = request.user
    is_hr = user.is_superuser or user.groups.filter(name='HR').exists()
    today = timezone.now().date()

    # Handle check-in / check-out
    if request.method == 'POST':
        try:
            employee = Employee.objects.get(user=user)
        except Employee.DoesNotExist:
            messages.error(request, 'No employee profile linked to your account.')
            return redirect('attendance')

        action_type = request.POST.get('action')
        attendance, created = Attendance.objects.get_or_create(
            employee=employee, date=today
        )

        if action_type == 'checkin':
            if attendance.check_in:
                messages.warning(request, 'You have already checked in today.')
            else:
                attendance.check_in = timezone.now().time()
                attendance.save()
                messages.success(request, 'Checked in successfully!')
        elif action_type == 'checkout':
            if not attendance.check_in:
                messages.warning(request, 'You need to check in first.')
            elif attendance.check_out:
                messages.warning(request, 'You have already checked out today.')
            else:
                attendance.check_out = timezone.now().time()
                attendance.save()
                messages.success(request, 'Checked out successfully!')

        return redirect('attendance')

    # Show records
    if is_hr:
        records = Attendance.objects.select_related('employee__user').order_by('-date')[:50]
    else:
        records = Attendance.objects.filter(
            employee__user=user
        ).select_related('employee__user').order_by('-date')[:50]

    # Check today's status for current user
    today_record = None
    try:
        emp = Employee.objects.get(user=user)
        today_record = Attendance.objects.filter(employee=emp, date=today).first()
    except Employee.DoesNotExist:
        pass

    context = {
        'records': records,
        'is_hr': is_hr,
        'today_record': today_record,
    }
    return render(request, 'employees/attendance.html', context)


@login_required(login_url='login')
def leave_list_view(request):
    """Leave requests — view, apply, approve/reject."""
    user = request.user
    is_hr = user.is_superuser or user.groups.filter(name='HR').exists()

    # Handle new leave application
    if request.method == 'POST':
        action_type = request.POST.get('action')

        if action_type == 'apply':
            try:
                employee = Employee.objects.get(user=user)
            except Employee.DoesNotExist:
                messages.error(request, 'No employee profile linked to your account.')
                return redirect('leave_list')

            start_date = request.POST.get('start_date')
            end_date = request.POST.get('end_date')
            reason = request.POST.get('reason', '')

            if start_date and end_date and reason:
                LeaveRequest.objects.create(
                    employee=employee,
                    start_date=start_date,
                    end_date=end_date,
                    reason=reason,
                )
                messages.success(request, 'Leave request submitted successfully!')
            else:
                messages.error(request, 'Please fill in all fields.')

        elif action_type == 'approve' and is_hr:
            leave_id = request.POST.get('leave_id')
            leave = get_object_or_404(LeaveRequest, pk=leave_id)
            leave.status = 'Approved'
            leave.save()
            self_send_leave_email(leave, 'Approved')
            messages.success(request, f'Leave request approved.')

        elif action_type == 'reject' and is_hr:
            leave_id = request.POST.get('leave_id')
            leave = get_object_or_404(LeaveRequest, pk=leave_id)
            leave.status = 'Rejected'
            leave.save()
            self_send_leave_email(leave, 'Rejected')
            messages.success(request, f'Leave request rejected.')

        return redirect('leave_list')

    # Show records
    if is_hr:
        leaves = LeaveRequest.objects.select_related('employee__user').order_by('-applied_on')
    else:
        leaves = LeaveRequest.objects.filter(
            employee__user=user
        ).select_related('employee__user').order_by('-applied_on')

    context = {
        'leaves': leaves,
        'is_hr': is_hr,
    }
    return render(request, 'employees/leave_list.html', context)


def self_send_leave_email(leave, status):
    """Send email notification for leave status change."""
    employee_email = leave.employee.user.email
    if not employee_email:
        return

    send_mail(
        subject=f'Leave Request {status}',
        message=(
            f'Hi {leave.employee.user.username},\n\n'
            f'Your leave request from {leave.start_date} to {leave.end_date} '
            f'has been {status.lower()}.\n\n'
            f'Reason submitted: {leave.reason}\n\n'
            f'Regards,\nEMS Team'
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[employee_email],
        fail_silently=True,
    )


# ─── REST API ViewSets (JWT Auth — unchanged) ───────────────────────────────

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
        self_send_leave_email(leave, 'Approved')
        return Response({'status': 'Leave approved'})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        leave = self.get_object()
        leave.status = 'Rejected'
        leave.save()
        self_send_leave_email(leave, 'Rejected')
        return Response({'status': 'Leave rejected'})
