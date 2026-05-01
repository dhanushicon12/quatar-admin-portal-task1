# 📘 CertifyMe — Full Stack Intern Assessment (Backend Implementation)

## 🚀 Project Overview

This repository contains my completed implementation for the **CertifyMe Full Stack Intern Assessment**. The task involved building a complete backend API using **Python and Flask**, connecting it to a pre-built Admin UI, and ensuring all data persists in a database using **SQLite/SQLAlchemy**.

The project successfully implements all the required user stories, including Authentication, Opportunity Management, and Collaborator Management, with a focus on seamless frontend-backend integration and secure session management.

## ⚙️ Tech Stack

- **Backend**: Python, Flask
- **Database**: SQLite (via SQLAlchemy)
- **Frontend**: Pre-built Admin UI (HTML, CSS, JavaScript)
- **Session Management**: Flask-Login / Flask-Session
- **Authentication**: Werkzeug Security (Password Hashing)

## 🧩 Features Implemented

### 1️⃣ Authentication
- **Admin Sign Up**: Secure registration with password hashing and validation (unique email, password matching, length checks).
- **Admin Login**: Session-based login with "Remember Me" functionality for persistent sessions.
- **Forgot Password**: Form implementation for password resets.

### 2️⃣ Opportunity Management
- **View All Opportunities**: Dashboard displaying only the opportunities created by the currently logged-in admin.
- **Add New Opportunity**: Asynchronous form submission to create new opportunities that are instantly rendered on the dashboard without a page refresh.
- **Edit Opportunity**: Pre-filled modal to update existing opportunity details dynamically.
- **Delete Opportunity**: Confirmation dialog followed by database removal and immediate UI update.
- **Data Persistence**: All operations interact directly with the SQLite database, ensuring data remains intact across sessions and server restarts.

### 3️⃣ Collaborator Management
- Full CRUD functionality for managing collaborators linked to the authenticated admin.

## 🛠️ How to Run Locally

### Prerequisites
- Python 3.8+ installed
- Git

### Installation Steps

1. **Clone the repository**
   ```bash
   git clone <your-repository-url>
   cd Test1-main
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   *(Note: Ensure you have generated a `requirements.txt` using `pip freeze > requirements.txt` if you haven't already).*
   ```bash
   pip install Flask Flask-SQLAlchemy Flask-Login Werkzeug
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Access the application**
   Open your browser and navigate to: `http://127.0.0.1:5000`

---
*This project was completed as part of the CertifyMe assessment.*
