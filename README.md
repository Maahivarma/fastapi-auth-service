# FastAPI Authentication Service

<div align="center">

![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-29A4D3?style=for-the-badge&logo=sqlalchemy&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**A production-ready, secure authentication service built with FastAPI, featuring JWT authentication, role-based access control, and comprehensive security features.**

[Features](#-features) • [Installation](#-installation) • [API Documentation](#-api-documentation) • [Architecture](#-architecture) • [Security](#-security)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [API Documentation](#-api-documentation)
- [Security Features](#-security-features)
- [Development](#-development)
- [Project Structure](#-project-structure)
- [Testing](#-testing)
- [Deployment](#-deployment)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🎯 Overview

FastAPI Authentication Service is a robust, production-ready authentication microservice that provides secure user authentication and authorization capabilities. Built with modern Python technologies, it offers:

- **JWT-based authentication** with access and refresh token support
- **Role-based access control (RBAC)** with three-tier permission system
- **Secure password hashing** using bcrypt with configurable rounds
- **Comprehensive logging** for authentication events and security monitoring
- **Startup validation** for database connectivity and security configuration
- **RESTful API** with automatic OpenAPI/Swagger documentation

### Use Cases

- Microservices authentication backend
- API gateway authentication layer
- Multi-tenant SaaS applications
- Enterprise authentication service
- Learning FastAPI and modern Python practices

---

## ✨ Features

### Authentication & Authorization
- 🔐 **JWT Authentication** - Access tokens (30min default) and refresh tokens (7 days default)
- 🔄 **Token Refresh** - Secure token rotation mechanism
- 🚪 **Logout** - Token versioning for immediate invalidation
- 👥 **User Registration** - Secure user onboarding with password strength validation
- 🎭 **Role-Based Access Control** - Three roles: USER, MANAGER, ADMIN
- 🔒 **Protected Endpoints** - Dependency-based route protection

### Security
- 🔑 **Bcrypt Password Hashing** - Configurable rounds (default: 12)
- 🛡️ **Token Versioning** - Prevents token reuse after logout
- 🔍 **Password Strength Validation** - Enforces strong passwords
- 📝 **Authentication Event Logging** - Comprehensive audit trail
- ⚠️ **Startup Security Checks** - Validates configuration on startup
- 🚫 **CORS Support** - Configurable cross-origin resource sharing

### Developer Experience
- 📚 **Auto-Generated API Docs** - Swagger UI and ReDoc
- 🐍 **Type Hints** - Full type coverage with Pydantic v2
- 🏗️ **Clean Architecture** - Separation of concerns (models, schemas, services, endpoints)
- 🔧 **VS Code Integration** - Pre-configured debug and task configurations
- 📊 **Health Check Endpoint** - Application monitoring support
- 🎨 **Consistent Error Handling** - Standardized error responses

### Database
- 🗄️ **SQLAlchemy ORM** - Database abstraction layer
- 🐘 **PostgreSQL Support** - Production-ready database support
- 💾 **SQLite Default** - Zero-configuration development database
- 🔄 **Database Migrations** - Easy schema management
- ✅ **Connection Pooling** - Optimized database connections

---

## 🛠️ Tech Stack

### Core Framework
- **[FastAPI](https://fastapi.tiangolo.com/)** `0.104.1` - Modern, fast web framework
- **[Uvicorn](https://www.uvicorn.org/)** `0.24.0` - ASGI server with auto-reload

### Database & ORM
- **[SQLAlchemy](https://www.sqlalchemy.org/)** `2.0.23` - Python SQL toolkit and ORM
- **[psycopg2-binary](https://www.psycopg.org/)** `2.9.9` - PostgreSQL adapter

### Data Validation
- **[Pydantic](https://docs.pydantic.dev/)** `2.5.0` - Data validation using Python type annotations
- **[Pydantic Settings](https://docs.pydantic.dev/latest/usage/pydantic_settings/)** `2.1.0` - Settings management
- **[email-validator](https://github.com/JoshData/python-email-validator)** `2.1.0` - Email validation

### Security
- **[python-jose](https://python-jose.readthedocs.io/)** `3.3.0` - JWT token encoding/decoding
- **[passlib](https://passlib.readthedocs.io/)** `1.7.4` - Password hashing with bcrypt

### Utilities
- **[python-multipart](https://github.com/andrew-d/python-multipart)** `0.0.6` - Form data parsing

---

## 🏗️ Architecture

### Design Patterns

```
┌─────────────────────────────────────────────────────────────┐
│                      FastAPI Application                     │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Endpoints  │→ │   Services   │→ │    Models    │      │
│  │   (Routes)   │  │  (Business   │  │   (SQLAlchemy│      │
│  │              │  │    Logic)    │  │     ORM)     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│         │                  │                  │            │
│         └──────────────────┴──────────────────┘            │
│                            │                                │
│                    ┌───────▼────────┐                        │
│                    │   Schemas      │                        │
│                    │   (Pydantic)   │                        │
│                    └────────────────┘                        │
│                                                               │
└───────────────────────────┬─────────────────────────────────┘
                            │
                    ┌───────▼────────┐
                    │    Database     │
                    │  (SQLite/PostgreSQL)│
                    └──────────────────┘
```

### Layer Responsibilities

1. **Endpoints Layer** (`app/api/v1/endpoints/`)
   - HTTP request/response handling
   - Route definitions and decorators
   - Dependency injection for authentication
   - Input validation via Pydantic schemas

2. **Services Layer** (`app/services/`)
   - Business logic implementation
   - Database operations abstraction
   - Data transformation
   - Error handling

3. **Models Layer** (`app/models/`)
   - SQLAlchemy ORM models
   - Database schema definition
   - Relationships and constraints

4. **Schemas Layer** (`app/schemas/`)
   - Pydantic models for validation
   - Request/response serialization
   - API contract definition

5. **Core Layer** (`app/core/`)
   - Configuration management
   - Security utilities (JWT, password hashing)
   - Exception handlers
   - Logging configuration
   - Startup checks

---

## 🚀 Installation

### Prerequisites

- **Python** 3.8 or higher
- **pip** (Python package manager)
- **Git** (for cloning the repository)
- **PostgreSQL** (optional, for production)

### Quick Start

```bash
# 1. Clone the repository
git clone <repository-url>
cd fastapi-auth-service

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Set up environment variables
cp env.example .env
# Edit .env with your configuration

# 6. Initialize database
python -m app.database.init_db

# 7. Run the application
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Verify Installation

Visit the following URLs to verify the installation:

- **API Root**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root (use `env.example` as a template):

```env
# Project Configuration
PROJECT_NAME=FastAPI Auth Service
VERSION=0.1.0
API_V1_STR=/api/v1

# Security
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
BCRYPT_ROUNDS=12

# Database
DATABASE_URL=sqlite:///./app.db
# For PostgreSQL: postgresql://user:password@localhost:5432/dbname

# CORS (comma-separated URLs)
BACKEND_CORS_ORIGINS=http://localhost:3000,http://localhost:8080

# Optional: Email Configuration
SMTP_TLS=True
SMTP_PORT=587
SMTP_HOST=smtp.gmail.com
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-password
EMAILS_FROM_EMAIL=noreply@example.com
EMAILS_FROM_NAME=FastAPI Auth Service
```

### Security Configuration

#### SECRET_KEY
Generate a secure secret key:
```python
import secrets
secrets.token_urlsafe(32)
```

#### BCRYPT_ROUNDS
- **10-12**: Recommended for most applications (balance of security and performance)
- **13-14**: Higher security, slower hashing (use for high-security applications)
- **< 10**: Not recommended (vulnerable to brute force)

#### Token Expiration
- **ACCESS_TOKEN_EXPIRE_MINUTES**: Short-lived tokens (default: 30 minutes)
- **REFRESH_TOKEN_EXPIRE_DAYS**: Long-lived tokens (default: 7 days)

---

## 📚 API Documentation

### Base URL
```
http://localhost:8000/api/v1
```

### Authentication Endpoints

#### Register User
```http
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecureP@ssw0rd",
  "role": "USER"
}
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "role": "USER",
  "is_active": true,
  "created_at": "2024-01-01T12:00:00",
  "message": "User registered successfully"
}
```

#### Login
```http
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecureP@ssw0rd"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### Refresh Token
```http
POST /auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

#### Get Current User
```http
GET /auth/me
Authorization: Bearer <access_token>
```

#### Logout
```http
POST /auth/logout
Authorization: Bearer <access_token>
```

### User Management Endpoints

#### List Users
```http
GET /users/?skip=0&limit=100
Authorization: Bearer <access_token>
```

#### Get User by ID
```http
GET /users/{user_id}
Authorization: Bearer <access_token>
```

#### Create User (Admin Only)
```http
POST /users/
Authorization: Bearer <admin_access_token>
Content-Type: application/json

{
  "email": "newuser@example.com",
  "password": "SecureP@ssw0rd",
  "role": "USER",
  "is_active": true
}
```

#### Update User
```http
PUT /users/{user_id}
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "email": "updated@example.com",
  "is_active": true
}
```

#### Delete User (Admin Only)
```http
DELETE /users/{user_id}
Authorization: Bearer <admin_access_token>
```

### Admin Endpoints

#### Admin Dashboard
```http
GET /admin/dashboard
Authorization: Bearer <admin_access_token>
```

#### Get All Users (Including Inactive)
```http
GET /admin/users/all?skip=0&limit=100
Authorization: Bearer <admin_access_token>
```

#### Activate User
```http
POST /admin/users/{user_id}/activate
Authorization: Bearer <admin_access_token>
```

#### Deactivate User
```http
POST /admin/users/{user_id}/deactivate
Authorization: Bearer <admin_access_token>
```

#### System Information
```http
GET /admin/system/info
Authorization: Bearer <admin_access_token>
```

### Manager Endpoints

#### Manager Dashboard
```http
GET /manager/dashboard
Authorization: Bearer <manager_access_token>
```

#### Get Active Users
```http
GET /manager/users/active?skip=0&limit=100
Authorization: Bearer <manager_access_token>
```

#### User Statistics
```http
GET /manager/users/statistics
Authorization: Bearer <manager_access_token>
```

### Role Management Endpoints

#### List Roles
```http
GET /roles/?skip=0&limit=100
Authorization: Bearer <access_token>
```

#### Create Role (Admin Only)
```http
POST /roles/
Authorization: Bearer <admin_access_token>
Content-Type: application/json

{
  "name": "CUSTOM_ROLE",
  "description": "Custom role description"
}
```

---

## 🔒 Security Features

### Password Security
- **Bcrypt Hashing**: Industry-standard password hashing
- **Configurable Rounds**: Adjustable security vs. performance trade-off
- **Automatic Rehashing**: Upgrades old password hashes on login
- **Strength Validation**: Enforces strong password requirements:
  - Minimum 8 characters
  - At least one uppercase letter
  - At least one lowercase letter
  - At least one digit
  - At least one special character

### Token Security
- **JWT Signing**: HMAC-SHA256 algorithm
- **Token Versioning**: Prevents token reuse after logout
- **Expiration**: Short-lived access tokens, long-lived refresh tokens
- **Token Claims**: Includes user ID, email, role, and version

### Authentication Security
- **Secure Credential Validation**: Prevents timing attacks
- **Generic Error Messages**: Prevents user enumeration
- **Token Blacklisting**: Optional token invalidation mechanism
- **IP Address Logging**: Tracks login attempts for security monitoring

### Authorization
- **Role-Based Access Control**: Three-tier permission system
  - **USER**: Basic access to own resources
  - **MANAGER**: Elevated access to user management
  - **ADMIN**: Full system access
- **Dependency Injection**: Clean, reusable authorization checks
- **Endpoint Protection**: Automatic 403 responses for unauthorized access

### Application Security
- **Startup Validation**: Checks database connectivity and security configuration
- **CORS Configuration**: Prevents unauthorized cross-origin requests
- **Error Handling**: Consistent error responses without information leakage
- **Logging**: Comprehensive audit trail for security events

---

## 💻 Development

### VS Code Setup

1. **Open Project**
   ```bash
   code .
   ```

2. **Select Python Interpreter**
   - Press `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (Mac)
   - Type: `Python: Select Interpreter`
   - Choose: `./venv/Scripts/python.exe` (Windows) or `./venv/bin/python` (Mac/Linux)

3. **Run with Debugger**
   - Press `F5` to start debugging
   - Select "Python: FastAPI" configuration
   - Server starts with hot-reload enabled

### Project Structure

```
fastapi-auth-service/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application entry point
│   │
│   ├── api/                       # API routes
│   │   └── v1/
│   │       ├── api.py             # API router aggregation
│   │       └── endpoints/         # Endpoint modules
│   │           ├── auth.py        # Authentication endpoints
│   │           ├── users.py        # User management endpoints
│   │           ├── roles.py       # Role management endpoints
│   │           ├── admin.py       # Admin-only endpoints
│   │           └── manager.py     # Manager-only endpoints
│   │
│   ├── auth/                      # Authentication module
│   │   └── dependencies.py        # Auth dependencies (get_current_user, etc.)
│   │
│   ├── core/                      # Core configuration
│   │   ├── config.py              # Application settings
│   │   ├── security.py            # Security utilities (JWT, password hashing)
│   │   ├── exceptions.py           # Custom exceptions and handlers
│   │   ├── logging_config.py      # Logging configuration
│   │   ├── startup.py             # Startup checks and validation
│   │   └── auth_logger.py         # Authentication event logging
│   │
│   ├── database/                  # Database configuration
│   │   ├── base.py                # SQLAlchemy engine and session
│   │   ├── init_db.py             # Database initialization script
│   │   └── utils.py               # Database utility functions
│   │
│   ├── models/                    # SQLAlchemy ORM models
│   │   ├── user.py                # User model
│   │   ├── role.py                # Role model
│   │   └── token_blacklist.py     # Token blacklist model
│   │
│   ├── schemas/                   # Pydantic schemas
│   │   ├── user.py                # User request/response schemas
│   │   ├── auth.py                # Authentication schemas
│   │   └── role.py                # Role schemas
│   │
│   └── services/                  # Business logic layer
│       ├── user_service.py        # User service (CRUD operations)
│       ├── role_service.py        # Role service
│       └── token_service.py       # Token blacklist service
│
├── .vscode/                       # VS Code configuration
│   ├── launch.json                # Debug configurations
│   ├── tasks.json                 # Task definitions
│   └── settings.json               # Workspace settings
│
├── logs/                          # Application logs (gitignored)
│   └── app.log                    # Main application log file
│
├── requirements.txt               # Python dependencies
├── env.example                    # Environment variables template
├── .gitignore                     # Git ignore rules
└── README.md                      # This file
```

### Code Style

This project follows **PEP 8** style guidelines. Recommended tools:

- **[Black](https://black.readthedocs.io/)** - Code formatter
- **[Flake8](https://flake8.pycqa.org/)** - Linting
- **[MyPy](https://mypy.readthedocs.io/)** - Type checking

### Development Workflow

1. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make Changes**
   - Write code following PEP 8
   - Add type hints
   - Update tests if applicable

3. **Test Locally**
   ```bash
   # Run application
   uvicorn app.main:app --reload
   
   # Test endpoints
   curl http://localhost:8000/health
   ```

4. **Commit Changes**
   ```bash
   git add .
   git commit -m "feat: add your feature description"
   ```

---

## 🧪 Testing

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html
```

### Test Structure

```
tests/
├── __init__.py
├── conftest.py           # Pytest fixtures
├── test_auth.py          # Authentication tests
├── test_users.py         # User management tests
└── test_roles.py         # Role management tests
```

### Example Test

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_register_user():
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "password": "TestP@ssw0rd",
            "role": "USER"
        }
    )
    assert response.status_code == 201
    assert "id" in response.json()
```

---

## 🚢 Deployment

### Production Checklist

- [ ] Change `SECRET_KEY` to a secure random value
- [ ] Set `BCRYPT_ROUNDS` to 12 or higher
- [ ] Configure PostgreSQL database
- [ ] Set up proper CORS origins
- [ ] Configure logging to file/remote service
- [ ] Set up SSL/TLS certificates
- [ ] Configure reverse proxy (Nginx/Traefik)
- [ ] Set up monitoring and alerting
- [ ] Configure backup strategy
- [ ] Review and update token expiration times

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment-Specific Configuration

```bash
# Development
DATABASE_URL=sqlite:///./app.db
SECRET_KEY=dev-secret-key

# Production
DATABASE_URL=postgresql://user:password@db:5432/authdb
SECRET_KEY=<generated-secure-key>
BCRYPT_ROUNDS=14
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. **Fork the repository**
2. **Create a feature branch** (`git checkout -b feature/amazing-feature`)
3. **Commit your changes** (`git commit -m 'feat: add amazing feature'`)
4. **Push to the branch** (`git push origin feature/amazing-feature`)
5. **Open a Pull Request**

### Commit Message Format

Follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes (formatting, etc.)
- `refactor:` Code refactoring
- `test:` Adding or updating tests
- `chore:` Maintenance tasks

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - The web framework used
- [SQLAlchemy](https://www.sqlalchemy.org/) - The ORM used
- [Pydantic](https://docs.pydantic.dev/) - Data validation library
- All contributors and the open-source community

---

## 📞 Support

For issues, questions, or contributions:

- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)

---

<div align="center">

**Built with ❤️ using FastAPI**

⭐ Star this repo if you find it helpful!

</div>
