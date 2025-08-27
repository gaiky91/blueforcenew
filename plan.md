# Service Marketplace Web Application - MVP Plan

## 1. Project Overview

A service marketplace platform connecting service providers (vendors) with consumers (users), featuring category-based service management, employee tracking, and service booking functionality.

### Tech Stack
- **Backend**: Flask (Python)
- **Frontend**: HTML, CSS, Tailwind CSS, ShadCN UI, JavaScript
- **Database**: PostgreSQL
- **Authentication**: Session-based with Flask-Login
- **Deployment**: Local development initially

## 2. System Architecture

### 2.1 High-Level Architecture
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │    Backend      │    │   Database      │
│   (HTML/CSS/JS) │◄──►│    (Flask)      │◄──►│  (PostgreSQL)   │
│   - Landing     │    │   - API Routes  │    │   - User Data   │
│   - Auth Pages  │    │   - Auth Logic  │    │   - Service Data│
│   - Dashboards  │    │   - Business    │    │   - Booking     │
│   - Service     │    │     Logic       │    │     History     │
│     Pages       │    │   - Data Models │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 2.2 Security Architecture
- Password hashing using bcrypt
- Session-based authentication with Flask-Login
- CSRF protection with Flask-WTF
- Input validation and sanitization
- SQL injection prevention with SQLAlchemy ORM
- Rate limiting for API endpoints
- Secure file upload handling

### 2.3 Scalability Considerations
- Modular Flask application structure
- Database indexing strategy
- Caching layer preparation (Redis ready)
- API versioning support
- Microservices-ready architecture

## 3. Database Schema

### 3.1 Enhanced Database Design

```sql
-- Users table (consolidated for vendors and regular users)
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    user_type VARCHAR(20) NOT NULL CHECK (user_type IN ('vendor', 'user', 'admin')),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Categories table
CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,
    category_name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Vendor profiles table (extends users table for vendors)
CREATE TABLE vendor_profiles (
    vendor_id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    business_name VARCHAR(200),
    business_description TEXT,
    business_address TEXT,
    primary_category_id INTEGER REFERENCES categories(category_id),
    rating DECIMAL(3,2) DEFAULT 0.00,
    total_reviews INTEGER DEFAULT 0,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Vendor categories (many-to-many relationship)
CREATE TABLE vendor_categories (
    id SERIAL PRIMARY KEY,
    vendor_id INTEGER REFERENCES vendor_profiles(vendor_id) ON DELETE CASCADE,
    category_id INTEGER REFERENCES categories(category_id) ON DELETE CASCADE,
    UNIQUE(vendor_id, category_id)
);

-- Employees table
CREATE TABLE employees (
    emp_id SERIAL PRIMARY KEY,
    emp_name VARCHAR(100) NOT NULL,
    vendor_id INTEGER REFERENCES vendor_profiles(vendor_id) ON DELETE CASCADE,
    category_id INTEGER REFERENCES categories(category_id),
    phone VARCHAR(20),
    email VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Service requests/bookings table
CREATE TABLE service_requests (
    request_id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    vendor_id INTEGER REFERENCES vendor_profiles(vendor_id) ON DELETE CASCADE,
    category_id INTEGER REFERENCES categories(category_id),
    service_description TEXT NOT NULL,
    requested_date DATE,
    requested_time TIME,
    status VARCHAR(20) DEFAULT 'initiated' CHECK (status IN ('initiated', 'accepted', 'in_progress', 'completed', 'cancelled')),
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    review_text TEXT,
    total_amount DECIMAL(10,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Admin logs table
CREATE TABLE admin_logs (
    log_id SERIAL PRIMARY KEY,
    admin_id INTEGER REFERENCES users(id),
    action VARCHAR(100) NOT NULL,
    target_table VARCHAR(50),
    target_id INTEGER,
    details JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_vendor_profiles_user_id ON vendor_profiles(user_id);
CREATE INDEX idx_service_requests_user_id ON service_requests(user_id);
CREATE INDEX idx_service_requests_vendor_id ON service_requests(vendor_id);
CREATE INDEX idx_service_requests_status ON service_requests(status);
CREATE INDEX idx_employees_vendor_id ON employees(vendor_id);
```

## 4. User Flows

### 4.1 Landing Page Flow
```
Landing Page
    ├── I'm a Service Provider (Vendor) → Vendor Auth
    ├── I'm Looking for Services (User) → User Auth
    └── Admin Login → Admin Auth
```

### 4.2 Vendor User Flow
```
Vendor Registration
    ├── Basic Info (username, email, password)
    ├── Business Details (name, description, address)
    ├── Select Primary Category
    └── Account Created → Vendor Dashboard

Vendor Dashboard
    ├── Dashboard Overview
    │   ├── Pending Requests
    │   ├── Active Services
    │   └── Earnings Summary
    ├── Manage Categories
    │   ├── Add New Category
    │   └── Update Service Categories
    ├── Manage Employees
    │   ├── Add Employee
    │   ├── Edit Employee
    │   ├── Delete Employee
    │   └── Assign to Category
    ├── Service Requests
    │   ├── View All Requests
    │   ├── Accept/Decline Requests
    │   ├── Update Request Status
    │   └── Complete Service
    └── Profile Management
        ├── Update Business Info
        ├── Change Password
        └── View Ratings/Reviews
```

### 4.3 User (Consumer) Flow
```
User Registration
    ├── Basic Info (username, email, password, phone)
    └── Account Created → User Dashboard

User Dashboard
    ├── Browse Services
    │   ├── View All Vendors
    │   ├── Filter by Category
    │   ├── Search by Location
    │   └── View Vendor Profiles
    ├── Book Service
    │   ├── Select Vendor
    │   ├── Choose Category
    │   ├── Provide Service Details
    │   ├── Select Date/Time
    │   └── Submit Request
    ├── My Bookings
    │   ├── View Active Bookings
    │   ├── View Booking History
    │   ├── Track Service Status
    │   └── Rate/Review Completed Services
    └── Profile Management
        ├── Update Personal Info
        └── Change Password
```

### 4.4 Admin Flow
```
Admin Dashboard
    ├── User Management
    │   ├── View All Users
    │   ├── Activate/Deactivate Users
    │   ├── View User Details
    │   └── Delete Users
    ├── Vendor Management
    │   ├── View All Vendors
    │   ├── Verify Vendors
    │   ├── View Vendor Performance
    │   └── Manage Vendor Categories
    ├── Category Management
    │   ├── Add New Categories
    │   ├── Edit Categories
    │   ├── Delete Categories
    │   └── View Category Usage
    ├── Service Management
    │   ├── View All Service Requests
    │   ├── Monitor Service Quality
    │   ├── Handle Disputes
    │   └── Generate Reports
    └── System Settings
        ├── Platform Configuration
        ├── Security Settings
        └── Backup Management
```

## 5. Application Structure

### 5.1 Backend Structure (Flask)
```
app/
├── __init__.py                 # Flask app initialization
├── config.py                  # Configuration settings
├── models/
│   ├── __init__.py
│   ├── user.py                # User model
│   ├── vendor.py              # Vendor model
│   ├── category.py            # Category model
│   ├── employee.py            # Employee model
│   └── service_request.py     # Service request model
├── routes/
│   ├── __init__.py
│   ├── auth.py                # Authentication routes
│   ├── admin/                 # Admin routes and business logic
│   │   ├── __init__.py
│   │   ├── dashboard.py       # Admin dashboard logic
│   │   ├── users.py           # User management logic
│   │   ├── vendors.py         # Vendor management logic
│   │   ├── categories.py      # Category management logic
│   │   └── reports.py         # Reports and analytics logic
│   ├── vendor/                # Vendor routes and business logic
│   │   ├── __init__.py
│   │   ├── dashboard.py       # Vendor dashboard logic
│   │   ├── employees.py       # Employee management logic
│   │   ├── categories.py      # Vendor category logic
│   │   ├── requests.py        # Service request handling logic
│   │   └── profile.py         # Vendor profile management logic
│   ├── user/                  # User routes and business logic
│   │   ├── __init__.py
│   │   ├── dashboard.py       # User dashboard logic
│   │   ├── browse.py          # Browse vendors/services logic
│   │   ├── booking.py         # Service booking logic
│   │   ├── bookings.py        # Booking history and management logic
│   │   └── profile.py         # User profile management logic
│   └── api.py                 # API endpoints
├── forms/
│   ├── __init__.py
│   ├── auth_forms.py          # Authentication forms
│   ├── vendor_forms.py        # Vendor forms
│   └── user_forms.py          # User forms
├── utils/
│   ├── __init__.py
│   ├── auth.py                # Authentication utilities
│   ├── validators.py          # Custom validators
│   └── helpers.py             # Helper functions
└── static/
    ├── css/
    ├── js/
    └── images/
```

### 5.2 Frontend Structure
```
templates/
├── base.html                  # Base template
├── index.html                 # Landing page
├── auth/
│   ├── login.html            # Login page
│   ├── register.html         # Registration page
│   └── forgot_password.html  # Password reset
├── vendor/
│   ├── dashboard.html        # Vendor dashboard
│   ├── employees.html        # Employee management
│   ├── categories.html       # Category management
│   ├── requests.html         # Service requests
│   └── profile.html          # Vendor profile
├── user/
│   ├── dashboard.html        # User dashboard
│   ├── browse.html           # Browse services
│   ├── booking.html          # Book service
│   ├── bookings.html         # My bookings
│   └── profile.html          # User profile
├── admin/
│   ├── dashboard.html        # Admin dashboard
│   ├── users.html            # User management
│   ├── vendors.html          # Vendor management
│   ├── categories.html       # Category management
│   └── reports.html          # Reports
└── components/
    ├── navbar.html           # Navigation component
    ├── sidebar.html          # Sidebar component
    ├── modals.html           # Modal components
    └── forms.html            # Form components
```

## 6. Data Flow Architecture

### 6.1 Request-Response Flow
```
1. User Browser → Frontend (HTML/CSS/JS)
2. Frontend → Flask Routes (HTTP Requests)
3. Flask Routes → Business Logic (Controllers)
4. Business Logic → Data Models (SQLAlchemy)
5. Data Models → PostgreSQL Database
6. Database → Data Models (Query Results)
7. Data Models → Business Logic (Processed Data)
8. Business Logic → Templates (Jinja2)
9. Templates → Frontend (Rendered HTML)
10. Frontend → User Browser (Response)
```

### 6.2 Authentication Flow
```
1. User submits credentials → Auth Route
2. Auth Route validates → User Model
3. Password verification → bcrypt
4. Session creation → Flask-Login
5. User object stored → Session
6. Redirect to dashboard → Based on user type
```

### 6.3 Service Booking Flow
```
1. User selects vendor → Browse Page
2. User fills booking form → Booking Form
3. Form submission → Service Request Route
4. Validation and processing → Service Request Model
5. Database insertion → PostgreSQL
6. Notification to vendor → Email/Dashboard
7. Vendor response → Status Update
8. Status update → Database
9. Notification to user → Dashboard/Email
```

## 7. API Endpoints

### 7.1 Authentication Endpoints
- `POST /auth/login` - User login
- `POST /auth/register` - User registration
- `POST /auth/logout` - User logout
- `POST /auth/forgot-password` - Password reset request
- `POST /auth/reset-password` - Password reset confirmation

### 7.2 Vendor Endpoints
- `GET /vendor/dashboard` - Vendor dashboard
- `GET /vendor/employees` - List employees
- `POST /vendor/employees` - Add employee
- `PUT /vendor/employees/<id>` - Update employee
- `DELETE /vendor/employees/<id>` - Delete employee
- `GET /vendor/requests` - List service requests
- `PUT /vendor/requests/<id>` - Update request status
- `GET /vendor/categories` - List vendor categories
- `POST /vendor/categories` - Add category to vendor

### 7.3 User Endpoints
- `GET /user/dashboard` - User dashboard
- `GET /user/vendors` - List all vendors
- `GET /user/vendors/category/<id>` - Filter vendors by category
- `POST /user/booking` - Create service booking
- `GET /user/bookings` - List user bookings
- `PUT /user/bookings/<id>/rate` - Rate completed service

### 7.4 Admin Endpoints
- `GET /admin/dashboard` - Admin dashboard
- `GET /admin/users` - List all users
- `PUT /admin/users/<id>/status` - Update user status
- `GET /admin/vendors` - List all vendors
- `PUT /admin/vendors/<id>/verify` - Verify vendor
- `GET /admin/categories` - List all categories
- `POST /admin/categories` - Create new category
- `GET /admin/reports` - Generate reports

## 8. Security Implementation

### 8.1 Authentication Security
- Password hashing with bcrypt (cost factor 12)
- Session timeout (30 minutes of inactivity)
- Account lockout after 5 failed attempts
- Password strength requirements
- Email verification for registration

### 8.2 Authorization
- Role-based access control (RBAC)
- Route protection decorators
- Resource ownership validation
- Admin privilege escalation protection

### 8.3 Data Protection
- SQL injection prevention (SQLAlchemy ORM)
- XSS protection (Jinja2 auto-escaping)
- CSRF protection (Flask-WTF)
- Input validation and sanitization
- File upload security

### 8.4 API Security
- Rate limiting (Flask-Limiter)
- Request size limits
- CORS configuration
- API versioning

## 9. Development Phases

### Phase 1: Foundation (Week 1-2)
1. Set up Flask application structure
2. Configure PostgreSQL database
3. Implement user authentication system
4. Create basic templates and navigation
5. Set up development environment

### Phase 2: Core Features (Week 3-4)
1. Implement vendor registration and profile
2. Create category management system
3. Build employee management for vendors
4. Develop user dashboard and vendor browsing
5. Implement service booking system

### Phase 3: Advanced Features (Week 5-6)
1. Add admin panel and user management
2. Implement rating and review system
3. Create reporting and analytics
4. Add search and filtering capabilities
5. Implement notification system

### Phase 4: Polish and Testing (Week 7-8)
1. UI/UX improvements with Tailwind CSS and ShadCN
2. Comprehensive testing (unit and integration)
3. Security auditing and penetration testing
4. Performance optimization
5. Documentation completion

## 10. Testing Strategy

### 10.1 Unit Testing
- Model testing (database operations)
- Form validation testing
- Utility function testing
- Authentication logic testing

### 10.2 Integration Testing
- Route testing (request/response)
- Database integration testing
- Email service testing
- File upload testing

### 10.3 End-to-End Testing
- User registration and login flow
- Service booking complete flow
- Vendor management operations
- Admin panel functionality

## 11. Deployment Considerations

### 11.1 Environment Configuration
- Development, staging, and production configs
- Environment variables for sensitive data
- Database connection pooling
- Logging configuration

### 11.2 Scalability Preparation
- Database connection pooling
- Static file serving optimization
- Caching strategy (Redis integration ready)
- Load balancing preparation

### 11.3 Monitoring and Maintenance
- Application logging
- Error tracking
- Performance monitoring
- Database backup strategy

## 12. Future Enhancements

### 12.1 Features for Version 2.0
- Real-time notifications (WebSocket)
- Mobile app development
- Payment gateway integration
- Advanced vendor analytics
- Multi-language support

### 12.2 Technical Improvements
- Microservices architecture migration
- API rate limiting and quotas
- Advanced caching strategies
- Container deployment (Docker)
- CI/CD pipeline implementation

---

This plan provides a comprehensive roadmap for building a robust, scalable, and secure service marketplace platform. The modular architecture ensures easy maintenance and future enhancements while the detailed schemas and flows provide clear implementation guidance.