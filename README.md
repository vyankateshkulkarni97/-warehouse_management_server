# Warehouse Management System – Backend API

## 1. Project Overview

The Warehouse Management System is a full-stack application designed to manage pallet storage, warehouse occupancy, shuttle status and role-based user access.

The backend provides REST APIs using Django REST Framework and maintains persistent application data using a relational database.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Django 5.2 | Application framework |
| Django REST Framework | REST API development |
| SQLite | Local database |
| JWT | Authentication |
| Django ORM | Database operations |
| Git and GitHub | Version control |

Supported Python version: [Specify tested version]

## 3. Core Features

- JWT-based authentication.
- Role-based access control.
- Warehouse management using a 5×5 grid.
- Management of 24 storage locations and one transfer point.
- Pallet loading and unloading.
- Warehouse occupancy monitoring.
- Shuttle status and battery monitoring.
- Seven-day historical occupancy dashboard.
- Administrative user management.

## 4. User Roles

| Feature | Admin | Auditor | Technician |
|---|---|---|---|
| View warehouse | Yes | Yes | Yes |
| View pallet details | Yes | Yes | Yes |
| View shuttle status | Yes | Yes | Yes |
| Load and unload pallets | Yes | No | Yes |
| Auditor dashboard | Yes | Yes | No |
| User management | Yes | No | No |

Backend authorization must enforce these permissions independently of frontend restrictions.

## 5. Local Installation

### Clone the repository

```bash
git clone <BACKEND_REPOSITORY_URL>
cd warehouse_management_server
```

### Create a virtual environment

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

Linux:

```bash
source venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure environment variables

Create a `.env` file using `.env.example` as a reference.

| Variable | Purpose |
|---|---|
| DJANGO_SECRET_KEY | Django secret key |
| DJANGO_DEBUG | Debug configuration |
| DJANGO_ALLOWED_HOSTS | Allowed hostnames |
| CORS_ALLOWED_ORIGINS | Permitted frontend origins |
| SQLITE_PATH | Local SQLite database path |

Use the variable names supported by the Django settings configuration.

### Apply database migrations

```bash
python manage.py migrate --noinput
```

### Initialize demo data

```bash
python manage.py seed_demo
```

The initialization command should prepare warehouse locations, shuttle information, sample historical data and demo users without creating duplicate records.

### Start the backend

```bash
python manage.py runserver 127.0.0.1:8000 --noreload
```

Local API URL:

http://127.0.0.1:8000/

## 6. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/auth/login/ | Authenticate user |
| POST | /api/auth/refresh/ | Refresh access token |
| GET | /api/auth/me/ | Current user details |
| GET | /api/warehouse/locations/ | Warehouse locations |
| POST | /api/warehouse/load/ | Load a pallet |
| POST | /api/warehouse/unload/ | Unload a pallet |

Additional API modules provide shuttle status, auditor statistics and administrative user management. Refer to the Django URL configuration for their exact routes.

## 7. Warehouse Business Rules

- A1 is reserved as the transfer point.
- The remaining 24 locations are available for pallet storage.
- Each storage location can hold only one pallet.
- Loading requires a valid destination and pallet information.
- Unloading removes the pallet from active warehouse stock.
- Warehouse operations require authorized users.
- Quantity must be a valid positive value.

## 8. Demo Accounts

| Username | Role |
|---|---|
| demo_admin | Admin |
| demo_auditor | Auditor |
| demo_technician | Technician |

Local evaluation credentials are supplied through:

- EVAL_ADMIN_USERNAME :- demo_admin
- EVAL_ADMIN_PASSWORD :- 12QWaszx@122
- EVAL_AUDITOR_USERNAME :- demo_auditor
- EVAL_AUDITOR_PASSWORD :- 12QWaszx@122
- EVAL_TECHNICIAN_USERNAME :- demo_technician
- EVAL_TECHNICIAN_PASSWORD :- 12QWaszx@122

Hosted passwords are not included in this repository.

## 9. Deployment

- Hosted API: https://vyankteshmkulkarni9028.pythonanywhere.com
- Frontend repository: https://github.com/vyankateshkulkarni97/warehouse_management_ui
- Hosting provider: pythonanywhere


## 10. Security Considerations

- JWT authentication.
- Backend role-based permission enforcement.
- Password hashing using Django authentication.
- Environment-based configuration.
- Restricted cross-origin access.
- Server-side input validation.

## 11. Limitations

- Physical shuttle hardware integration is outside the project scope.
- Shuttle movement animation and battery simulation are not required.
- Historical occupancy may include synthetic demonstration data.
- Additional implementation and deployment limitations: [Specify actual limitations].
