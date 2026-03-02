# 🎓 Placement Prediction System (PPS)

AI-powered placement prediction using Machine Learning — Full Stack Application.

---

## 🏗️ Project Structure

```
placement-prediction/
├── backend/
│   └── main.py              # HTTP REST API server (stdlib only)
├── frontend/
│   ├── css/
│   │   └── style.css         # Dark theme UI
│   ├── js/
│   │   └── api.js            # API client + auth utilities
│   ├── pages/
│   │   ├── dashboard.html    # Student dashboard
│   │   ├── predict.html      # Prediction form (3-step wizard)
│   │   ├── history.html      # Prediction history
│   │   ├── admin-login.html  # Admin login
│   │   ├── admin-dashboard.html # Admin overview
│   │   ├── admin-students.html  # Student management
│   │   └── admin-reports.html  # Analytics & reports
│   └── index.html            # Student login/register
├── ml/
│   ├── train_model.py        # ML training script
│   ├── model.pkl             # Trained Random Forest model
│   ├── scaler.pkl            # Feature scaler
│   └── feature_names.pkl     # Feature names
├── database/
│   ├── db.py                 # SQLite setup
│   └── placement.db          # SQLite database
├── start.sh                  # One-click startup
└── README.md
```

---

## 🚀 Quick Start

### Option 1: Shell Script
```bash
chmod +x start.sh
./start.sh
```

### Option 2: Manual
```bash
# 1. Train the ML model
python3 ml/train_model.py

# 2. Initialize database
python3 database/db.py

# 3. Start API server
python3 -m backend.main
```

Then open `frontend/index.html` in your browser.

---

## 🔑 Credentials

| Role    | Username / Email    | Password   |
|---------|---------------------|------------|
| Admin   | admin               | admin123   |
| Student | Register yourself   | —          |

---

## 🤖 Machine Learning

- **Model**: Random Forest Classifier (sklearn)
- **Accuracy**: ~95%
- **Features**: CGPA, 10th %, 12th %, Communication Skills, Technical Skills, Internship Experience, Projects Count, Certifications, Aptitude Score
- **Output**: Placed / Not Placed + probability percentage

---

## 🌐 API Endpoints

| Method | Endpoint                  | Description           | Auth    |
|--------|---------------------------|-----------------------|---------|
| POST   | /api/auth/register        | Student registration  | None    |
| POST   | /api/auth/login           | Student login         | None    |
| POST   | /api/auth/admin/login     | Admin login           | None    |
| POST   | /api/predict              | Get placement prediction | Student |
| GET    | /api/student/predictions  | Prediction history    | Student |
| GET    | /api/student/profile      | Student profile       | Student |
| GET    | /api/admin/students       | All students list     | Admin   |
| GET    | /api/admin/predictions    | All predictions       | Admin   |
| GET    | /api/admin/stats          | Platform statistics   | Admin   |
| GET    | /health                   | Health check          | None    |

---

## 🛠️ Tech Stack

| Layer     | Technology              |
|-----------|-------------------------|
| Frontend  | HTML5, CSS3, JavaScript |
| Charts    | Chart.js                |
| Backend   | Python (stdlib HTTP)    |
| Auth      | Custom HMAC JWT tokens  |
| Database  | SQLite3                 |
| ML        | scikit-learn (Random Forest) |
| Fonts     | Google Fonts (Syne + DM Sans) |

---

## ✨ Features

### Student Panel
- ✅ Register & Login
- ✅ 3-step prediction wizard (Academics → Skills → Experience)
- ✅ AI placement prediction with probability
- ✅ Performance analysis & personalized tips
- ✅ Dashboard with charts
- ✅ Full prediction history with filtering

### Admin Panel
- ✅ Secure admin login
- ✅ Dashboard with key metrics
- ✅ Student management with filters
- ✅ View individual student prediction history
- ✅ Reports & analytics with charts
- ✅ Top performers leaderboard

---

## 📊 Database Schema

```sql
-- Users (Students)
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,   -- SHA-256 hashed
    created_at TEXT
);

-- Admin accounts
CREATE TABLE admin (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    created_at TEXT
);

-- Predictions
CREATE TABLE predictions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    cgpa REAL, tenth_percentage REAL, twelfth_percentage REAL,
    communication_skills INTEGER, technical_skills INTEGER,
    internship_experience INTEGER, projects_count INTEGER,
    certifications INTEGER, aptitude_score REAL,
    placed INTEGER, probability REAL,
    created_at TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```
