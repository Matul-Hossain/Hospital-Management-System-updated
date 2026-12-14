#  – Hospital Management System

## 1. Project Overview

MediCore is a web-based Hospital Management System developed to simplify and organize daily hospital administrative activities. The system provides a centralized platform for managing patients, doctors, appointments, prescriptions, medicines, and billing information.

The project is developed as part of the Software Project III course to demonstrate practical knowledge of web application development, database management, frontend design, backend integration, and software project management.

## 2. Project Objectives

- To simplify hospital administrative activities.
- To manage patient and doctor information efficiently.
- To organize appointment and prescription records.
- To manage medicine and billing information.
- To provide a user-friendly and organized interface.
- To demonstrate database integration and dynamic web application functionality.

## 3. Key Features

### User Authentication
- User login and logout functionality.
- Session-based access to the application.

### Dashboard
- Centralized dashboard for accessing different modules.
- Overview of hospital management activities.

### Patient Management
- Add new patient records.
- View and manage patient information.
- Update and delete patient records.

### Doctor Management
- Add and manage doctor information.
- View doctor details.
- Update and delete doctor records.

### Appointment Management
- Create and manage appointments.
- View appointment information.

### Prescription Management
- Manage patient prescriptions.
- Maintain prescription-related information.

### Medicine Management
- Manage medicine information.
- View available medicine records.

### Billing Management
- Manage patient billing information.
- Calculate billing totals using charge components.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| HTML5 | Structure of web pages |
| CSS3 | Styling and responsive interface |
| JavaScript | Dynamic frontend functionality |
| Python | Backend programming |
| Flask | Web application framework |
| MySQL | Relational database management |
| Git & GitHub | Version control and source-code hosting |

## 5. System Requirements

Before running the project, make sure the following software is installed:

- Python 3.x
- MySQL Server
- MySQL Workbench (recommended for database management)
- Git (optional, for cloning the repository)
- A modern web browser

## 6. Project Installation and Setup

Follow the steps below to run the project on a local computer.

### Step 1: Clone the Repository

Open a terminal or command prompt and run:

```bash
git clone https://github.com/Matul-Hossain/Hospital-Management-System-updated.git
```

Navigate to the project directory:

```bash
cd Hospital-Management-System-updated
```

Alternatively, download the repository as a ZIP file from GitHub and extract it.

### Step 2: Create a Python Virtual Environment

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### Step 3: Install Required Packages

Install the required Python dependencies:

```bash
pip install -r requirements.txt
```

### Step 4: Configure MySQL Database

1. Start the MySQL Server.
2. Open MySQL Workbench and connect to the local MySQL instance.
3. Locate the SQL database script included in the project repository.
4. Open and execute the SQL script in MySQL Workbench to create the required database and tables.
5. Configure the database connection settings according to your local MySQL configuration.

**Important:** The database host, username, password, and database name must match the local MySQL configuration. Do not publish database passwords or secret keys in the public repository.

### Step 5: Run the Flask Application

Open the terminal in the project directory and navigate to the backend folder:

```bash
cd backend
```

Run the Flask application:

```bash
python app.py
```

If the application starts successfully, the terminal will display the local server address.

Open that address in a web browser to access MediCore.

## 7. Project Structure

```text
Hospital-Management-System/
│
├── backend/
│   ├── app.py
│   └── database.py
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── patients.html
│   ├── doctors.html
│   ├── appointments.html
│   ├── prescriptions.html
│   ├── medicines.html
│   └── billing.html
│
├── static/
│   ├── css/
│   └── js/
│
├── uploads/
│
├── screenshots/
│
├── requirements.txt
└── README.md
```

*Note: The structure above shows the main project components. Additional files may be present in the repository.*

## 8. Screenshots

Screenshots of the running application can be added here to demonstrate the user interface and major modules.

- Login Page
- Dashboard
- Patient Management
- Doctor Management
- Appointment Management
- Billing Management

## 9. Group Members

| No. | Name | Student ID |
|---|---|---|
| 1 | | |
| 2 | | |
| 3 | | |
| 4 | | |
| 5 | | |

## 10. Course Information

**Course:** Software Project III  
**Department:** Computer Science and Engineering (CSE)  
**University:** Daffodil International University

## 11. Future Improvements

- Improved security and role-based access control.
- Better database configuration and validation.
- Enhanced responsive user interface.
- Additional reporting and analytics features.
- Online deployment for remote access.

## 12. Repository

GitHub Repository:  
https://github.com/Matul-Hossain/Hospital-Management-System-updated

---

**MediCore – Hospital Management System**  
Developed as an academic project for Software Project III.
