# Employee Management System

A RESTful API built with **Django** and **Django REST Framework** for managing employees, departments, attendance tracking, and leave requests with role-based access control and JWT authentication.

---

## Features

- **Employee Management** — Create, update, view, and delete employee records linked to Django's User model
- **Department Management** — Organize employees into departments
- **Attendance Tracking** — Record daily check-in/check-out times for employees
- **Leave Request System** — Submit, approve, and reject leave requests with status tracking
- **Role-Based Access Control** — Superusers and HR group members see all data; regular employees see only their own
- **JWT Authentication** — Secure API access using JSON Web Tokens (SimpleJWT)
- **Filtering & Search** — Filter employees by department/designation and search by username/designation

---

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.x | Programming Language |
| Django 5.2 | Web Framework |
| Django REST Framework | REST API |
| SimpleJWT | JWT Authentication |
| django-filters | Filtering & Search |
| SQLite | Database (default) |

---

## Project Structure

```
Employee management system/
├── EMS_project/
│   ├── EMS_project/          # Project configuration
│   │   ├── settings.py       # Django settings
│   │   ├── urls.py           # Root URL configuration
│   │   ├── wsgi.py
│   │   └── asgi.py
│   ├── employees/            # Main application
│   │   ├── models.py         # Database models
│   │   ├── views.py          # API ViewSets
│   │   ├── serializers.py    # DRF serializers
│   │   ├── urls.py           # API route registration
│   │   ├── admin.py          # Admin panel registration
│   │   └── tests.py          # Unit tests
│   ├── db.sqlite3            # SQLite database
│   └── manage.py             # Django management script
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/sohelahmedangadi/Employee-Management-System.git
   cd employee-management-system
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install django djangorestframework djangorestframework-simplejwt django-filter
   ```

4. **Apply database migrations**
   ```bash
   cd EMS_project
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create a superuser**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

   The API will be available at `http://127.0.0.1:8000/`

---

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/token/` | Obtain JWT access & refresh tokens |
| POST | `/api/token/refresh/` | Refresh an expired access token |

### Departments

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/departments/` | List all departments |
| POST | `/api/departments/` | Create a new department |
| GET | `/api/departments/{id}/` | Retrieve a department |
| PUT | `/api/departments/{id}/` | Update a department |
| DELETE | `/api/departments/{id}/` | Delete a department |

### Employees

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/employees/` | List employees (filtered by role) |
| POST | `/api/employees/` | Create a new employee |
| GET | `/api/employees/{id}/` | Retrieve an employee |
| PUT | `/api/employees/{id}/` | Update an employee |
| DELETE | `/api/employees/{id}/` | Delete an employee |

**Query Parameters:**
- `?department={id}` — Filter by department
- `?designation={value}` — Filter by designation
- `?search={query}` — Search by designation or username

### Attendance

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/attendance/` | List attendance records |
| POST | `/api/attendance/` | Record attendance |
| GET | `/api/attendance/{id}/` | Retrieve an attendance record |

**Query Parameters:**
- `?date={YYYY-MM-DD}` — Filter by date
- `?employee={id}` — Filter by employee

### Leave Requests

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/leaves/` | List leave requests |
| POST | `/api/leaves/` | Submit a leave request |
| GET | `/api/leaves/{id}/` | Retrieve a leave request |
| POST | `/api/leaves/{id}/approve/` | Approve a leave request |
| POST | `/api/leaves/{id}/reject/` | Reject a leave request |

**Query Parameters:**
- `?status={Pending\|Approved\|Rejected}` — Filter by status
- `?employee={id}` — Filter by employee

---

## Authentication & Authorization

### Getting a Token

```bash
curl -X POST http://127.0.0.1:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "your_username", "password": "your_password"}'
```

**Response:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOi...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOi..."
}
```

### Using the Token

```bash
curl -H "Authorization: Bearer <access_token>" \
  http://127.0.0.1:8000/api/employees/
```

### Role-Based Access

| Role | Access Level |
|---|---|
| **Superuser** | Full access to all records |
| **HR Group** | Full access to all records |
| **Employee** | View/manage only their own records |

---

## Database Models

**Department**
- name

**Employee** (linked to Django User)
- user — one-to-one link to User
- department — belongs to a Department
- designation
- phone
- date_joined

**Attendance** (linked to Employee)
- employee
- date
- check_in
- check_out

**LeaveRequest** (linked to Employee)
- employee
- start_date
- end_date
- reason
- status — Pending, Approved, or Rejected

---

## Running Tests

```bash
cd EMS_project
python manage.py test
```

---

## License

This project is open-source and available under the [MIT License](LICENSE).

---

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/new-feature`)
3. Commit your changes (`git commit -m 'Add new feature'`)
4. Push to the branch (`git push origin feature/new-feature`)
5. Open a Pull Request
