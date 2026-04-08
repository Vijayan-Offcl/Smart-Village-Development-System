# 🏘️ Smart Village Development System

A comprehensive full-stack web application for managing and monitoring village development activities digitally. Built as a **Final Year Computer Science Project**.

---

## 📋 Table of Contents

- [Project Overview](#project-overview)
- [Technology Stack](#technology-stack)
- [Features](#features)
- [Folder Structure](#folder-structure)
- [Installation & Setup](#installation--setup)
- [How to Run](#how-to-run)
- [Login Credentials](#login-credentials)
- [Database Schema](#database-schema)
- [REST API Endpoints](#rest-api-endpoints)
- [Screenshots Description](#screenshots-description)
- [Security Features](#security-features)
- [Future Enhancements](#future-enhancements)

---

## 📖 Project Overview

The **Smart Village Development System** is a web-based platform that enables village administrators and citizens to digitally manage village development activities including:

- Public Complaint Management
- Water Supply Monitoring
- Electricity Usage Monitoring
- Waste Management Tracking
- Government Scheme Awareness & Application
- Health and Education Tracking
- Budget and Fund Allocation Monitoring
- Village Announcements

---

## 🛠️ Technology Stack

| Component | Technology |
|-----------|-----------|
| **Frontend** | HTML5, CSS3, JavaScript (ES6+), Bootstrap 5 |
| **Backend** | Python Flask 3.0 |
| **Database** | SQLite (via SQLAlchemy ORM) |
| **Charts** | Chart.js 4.x |
| **Icons** | Bootstrap Icons |
| **Fonts** | Google Fonts (Inter) |
| **Authentication** | Flask-Login with Werkzeug password hashing |
| **Forms** | Flask-WTF with CSRF protection |

---

## ✨ Features

### Admin Panel
- ✅ Dashboard with statistics cards and charts
- ✅ Complaint management (view, update status, add remarks)
- ✅ Government scheme CRUD operations
- ✅ Scheme application review (approve/reject)
- ✅ Resource monitoring (water, electricity, waste)
- ✅ Announcement management
- ✅ User management
- ✅ Reports & Analytics with interactive charts
- ✅ Budget utilization tracking

### Citizen Portal
- ✅ User registration and login
- ✅ Submit and track complaints
- ✅ Browse and apply for government schemes
- ✅ View application status
- ✅ View village announcements
- ✅ Profile management

### Extra Features
- ✅ Dark mode toggle
- ✅ Responsive design (mobile-friendly)
- ✅ Search and filter functionality
- ✅ Pagination for tables
- ✅ REST API endpoints
- ✅ Animated counter statistics
- ✅ Scroll animations
- ✅ Flash message notifications
- ✅ Form validation (client + server)

---

## 📁 Folder Structure

```
VD 1/
├── app.py                  # Main Flask application (routes, controllers)
├── config.py               # Configuration settings
├── models.py               # SQLAlchemy database models
├── init_db.py              # Database initialization with sample data
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── PROJECT_REPORT.md       # Final Year Project Report
│
├── static/
│   ├── css/
│   │   └── style.css       # Custom stylesheet (700+ lines)
│   ├── js/
│   │   └── main.js         # Client-side JavaScript
│   └── uploads/            # File uploads directory
│
├── templates/
│   ├── base.html           # Base template with navbar & footer
│   ├── index.html          # Landing/Home page
│   ├── about.html          # About page
│   │
│   ├── auth/
│   │   ├── login.html      # Login page
│   │   └── register.html   # Registration page
│   │
│   ├── admin/
│   │   ├── dashboard.html       # Admin dashboard
│   │   ├── complaints.html      # Manage complaints
│   │   ├── schemes.html         # Manage schemes
│   │   ├── scheme_form.html     # Add/Edit scheme form
│   │   ├── applications.html    # Manage applications
│   │   ├── resources.html       # Resource monitoring
│   │   ├── resource_form.html   # Add resource record
│   │   ├── announcements.html   # Manage announcements
│   │   ├── announcement_form.html # Add announcement
│   │   ├── users.html           # User management
│   │   └── reports.html         # Reports & Analytics
│   │
│   ├── user/
│   │   ├── dashboard.html       # Citizen dashboard
│   │   ├── complaints.html      # My complaints
│   │   ├── complaint_form.html  # Submit complaint
│   │   ├── schemes.html         # Browse schemes
│   │   ├── applications.html    # My applications
│   │   └── profile.html         # User profile
│   │
│   └── errors/
│       ├── 404.html
│       ├── 500.html
│       └── 403.html
│
└── village_dev.db          # SQLite database (auto-generated)
```

---

## ⚙️ Installation & Setup

### Prerequisites
- **Python 3.8+** installed
- **pip** (Python package manager)

### Step 1: Navigate to the project directory
```bash
cd "d:\C Disk\C Desktop\Project\Village Development\VD 1"
```

### Step 2: Create a virtual environment (recommended)
```bash
python -m venv venv
```

### Step 3: Activate the virtual environment
**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### Step 4: Install dependencies
```bash
pip install -r requirements.txt
```

### Step 5: Initialize the database with sample data
```bash
python init_db.py
```

---

## 🚀 How to Run

### Start the Flask development server:
```bash
python app.py
```

### Open in browser:
```
http://localhost:5000
```

---

## 🔐 Login Credentials

| Role | Email | Password |
|------|-------|----------|
| **Admin** | admin@village.com | admin123 |
| **Citizen** | rajesh@village.com | citizen123 |
| **Citizen** | sunita@village.com | citizen123 |
| **Citizen** | amit@village.com | citizen123 |

---

## 🗃️ Database Schema

### Users Table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER (PK) | Auto-increment ID |
| name | VARCHAR(100) | User's full name |
| email | VARCHAR(120) | Unique email address |
| phone | VARCHAR(15) | Phone number |
| address | VARCHAR(255) | Residential address |
| password_hash | VARCHAR(256) | Bcrypt hashed password |
| role | VARCHAR(20) | 'admin' or 'citizen' |
| is_active | BOOLEAN | Account status |
| created_at | DATETIME | Registration timestamp |

### Complaints Table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER (PK) | Auto-increment ID |
| user_id | INTEGER (FK) | Reference to Users |
| title | VARCHAR(200) | Complaint title |
| description | TEXT | Detailed description |
| category | VARCHAR(50) | water/electricity/road/sanitation/other |
| priority | VARCHAR(20) | low/medium/high/urgent |
| status | VARCHAR(20) | pending/in_progress/resolved/rejected |
| admin_remarks | TEXT | Admin's response |
| created_at | DATETIME | Submission date |
| updated_at | DATETIME | Last update date |

### Schemes Table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER (PK) | Auto-increment ID |
| name | VARCHAR(200) | Scheme name |
| description | TEXT | Scheme details |
| eligibility | TEXT | Eligibility criteria |
| benefits | TEXT | Benefits provided |
| department | VARCHAR(100) | Issuing department |
| last_date | DATE | Last date to apply |
| is_active | BOOLEAN | Active/Inactive |

### Applications Table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER (PK) | Auto-increment ID |
| scheme_id | INTEGER (FK) | Reference to Schemes |
| user_id | INTEGER (FK) | Reference to Users |
| status | VARCHAR(20) | pending/approved/rejected |
| remarks | TEXT | Admin remarks |

### Resources Table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER (PK) | Auto-increment ID |
| resource_type | VARCHAR(30) | water/electricity/waste |
| area | VARCHAR(100) | Village area/sector |
| usage_value | FLOAT | Usage amount |
| unit | VARCHAR(20) | KL/MWh/Tonnes |
| month | VARCHAR(20) | Month name |
| year | INTEGER | Year |

### Announcements Table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER (PK) | Auto-increment ID |
| title | VARCHAR(200) | Announcement title |
| content | TEXT | Full content |
| category | VARCHAR(50) | general/urgent/event/notice |
| is_active | BOOLEAN | Active/Inactive |

### Budgets Table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER (PK) | Auto-increment ID |
| category | VARCHAR(100) | Budget category |
| allocated_amount | FLOAT | Amount allocated |
| spent_amount | FLOAT | Amount spent |
| financial_year | VARCHAR(10) | e.g., "2025-26" |

---

## 🔌 REST API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/stats` | System statistics |
| GET | `/api/complaints/stats` | Complaint analytics |
| GET | `/api/resources/<type>` | Resource usage data |
| GET | `/api/budget` | Budget allocation data |

---

## 📸 Screenshots Description

1. **Landing Page** - Hero section with gradient background, animated stats, feature cards, active schemes, announcements
2. **Login Page** - Clean auth card with glassmorphism effect, demo credentials
3. **Admin Dashboard** - 8 stat cards, complaint doughnut chart, budget bar chart, recent data tables
4. **Admin Complaints** - Filtered table with status badges, update modals
5. **Admin Reports** - 6 interactive charts (complaint status, categories, water/electricity trends, budget utilization, applications)
6. **Admin Schemes** - CRUD table with edit/delete actions
7. **Citizen Dashboard** - Personal stats, quick actions, complaint history, announcements
8. **Browse Schemes** - Card grid with apply buttons, search functionality
9. **Submit Complaint** - Form with category/priority dropdowns
10. **User Profile** - Avatar, editable fields, password change

---

## 🔒 Security Features

- **Password Hashing**: Werkzeug `generate_password_hash` / `check_password_hash`
- **CSRF Protection**: Flask-WTF CSRF tokens
- **Session Management**: Flask-Login session handling
- **Input Validation**: Server-side + client-side validation
- **SQL Injection Prevention**: SQLAlchemy ORM parameterized queries
- **Role-Based Access Control**: Custom `@admin_required` and `@citizen_required` decorators

---

## 🔮 Future Enhancements

1. SMS/Email notification system
2. Export reports as PDF
3. Geo-location based complaint tracking
4. Multi-language support (Hindi, regional languages)
5. Real-time chat between admin and citizens
6. Mobile application (React Native / Flutter)
7. AI-powered complaint categorization
8. IOT integration for real-time resource monitoring
9. Payment gateway for tax collection
10. Document upload for scheme applications

---

## 📄 License

This project is developed for educational purposes as a Final Year Project.

---

**Developed with ❤️ for Digital India Initiative**
