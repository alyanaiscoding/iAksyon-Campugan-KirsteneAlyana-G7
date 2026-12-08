# iAksyon – Community Issue Reporting and Monitoring System

**A Web-Based Community Issue Reporting and Monitoring System**

**Live Application:** https://iaksyon.onrender.com  
**GitHub Repository:** https://github.com/alyanaiscoding/iAksyon-Campugan-KirsteneAlyana-G7

---

## 1. Project Overview

iAksyon is a web-based Community Issue Reporting and Monitoring System designed to provide residents with an accessible platform for reporting community-related concerns and help barangay administrators monitor and manage submitted reports.

The system allows residents to report issues such as damaged roads, garbage accumulation, flooding, and malfunctioning streetlights. Residents can provide descriptions, specify the location, attach supporting photos, and monitor the progress of their submitted reports.

Barangay administrators can access an administrative dashboard to review submitted reports, view supporting information, update report statuses, and monitor community concerns through an analytics dashboard.

The goal of iAksyon is to make community issue reporting more organized, accessible, and manageable.

## 2. Project Objectives

- Provide residents with an online platform for reporting community issues.
- Allow residents to submit reports with descriptions, locations, and supporting photos.
- Enable residents to monitor the status of their submitted reports.
- Provide administrators with tools for reviewing and managing community reports.
- Help administrators monitor community concerns through an analytics dashboard.
- Maintain organized and protected records of submitted reports.

## 3. User Roles

### Resident

Residents can:
- Create an account and log in.
- View and update their profile information.
- Submit community issue reports.
- Upload supporting photos.
- View their submitted reports.
- Monitor report statuses.
- Edit or delete their own reports while the status is Pending.

### Administrator

Administrators can:
- Access the administrative dashboard.
- View submitted community reports.
- Review report details and supporting photos.
- Update report statuses.
- Monitor reports through the analytics dashboard.

## 4. System Features

| Feature | Description |
|---|---|
| User Registration | Allows residents to create an account. |
| User Authentication | Provides secure login and logout functionality. |
| Role-Based Access | Separates resident and administrator permissions. |
| Profile Management | Allows residents to view and update their profile. |
| Report Submission | Allows residents to submit community concerns. |
| Photo Upload | Supports optional supporting photos for reports. |
| My Reports | Allows residents to view and monitor their reports. |
| Report Management | Allows residents to edit or delete their own Pending reports. |
| Administrative Dashboard | Provides administrators access to report monitoring features. |
| Status Management | Allows administrators to update report statuses. |
| Analytics Dashboard | Displays summarized information about submitted reports. |
| Protected Photo Access | Restricts access to report photos based on user authorization. |
| Custom Error Page | Displays a custom 404 page for unavailable pages. |

### Report Categories

- Road
- Garbage
- Flooding
- Streetlight
- Other

### Report Statuses

- **Pending** – The report has been submitted and is awaiting action.
- **In Progress** – The reported concern is currently being addressed.
- **Resolved** – The reported concern has been marked as resolved.

## 5. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Django | Backend web framework |
| HTML | Web page structure |
| CSS | Interface styling |
| JavaScript | Frontend interactions |
| PostgreSQL | Production database |
| Supabase | Hosted database and file storage services |
| Supabase Storage | Storage for uploaded report photos |
| Render | Application hosting and deployment |
| Gunicorn | Production application server |
| WhiteNoise | Static file serving |
| Git | Version control |
| GitHub | Source code repository |

## 6. System Architecture

iAksyon follows a web-based client-server architecture.

The general application flow is:

1. Residents and administrators access the application through a web browser.
2. Requests are processed by the Django application hosted on Render.
3. Django handles authentication, authorization, report processing, and application logic.
4. Supabase PostgreSQL stores application records.
5. Supabase Storage stores uploaded report photos.
6. The application returns the requested information to the user's browser.

### Deployment Architecture

- **Application Hosting:** Render
- **Database:** Supabase PostgreSQL
- **File Storage:** Supabase Storage
- **Application Server:** Gunicorn
- **Static Files:** WhiteNoise

## 7. Installation and Local Setup

Follow these steps to run iAksyon locally.

### Prerequisites

Make sure the following are installed:

- Python
- Git
- A code editor such as Visual Studio Code

### Step 1: Clone the Repository

```bash
git clone https://github.com/alyanaiscoding/iAksyon-Campugan-KirsteneAlyana-G7.git
```

### Step 2: Navigate to the Project Folder

```bash
cd iAksyon-Campugan-KirsteneAlyana-G7
```

### Step 3: Create a Virtual Environment

```bash
python3 -m venv venv
```

### Step 4: Activate the Virtual Environment

For macOS and Linux:

```bash
source venv/bin/activate
```

For Windows:

```bash
venv\Scripts\activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure Environment Variables

Configure the required environment variables according to the project's Django settings.

For a local development setup, configure the appropriate Django secret key and database settings.

For production, configure the required database and Supabase Storage credentials through the hosting platform's environment variables.

**Important:** Never commit `.env` files, secret keys, database passwords, or Supabase credentials to GitHub.

### Step 7: Apply Database Migrations

```bash
python manage.py migrate
```

### Step 8: Create an Administrator Account (If Needed)

```bash
python manage.py createsuperuser
```

Follow the prompts to create an administrator account.

### Step 9: Run the Development Server

```bash
python manage.py runserver
```

Open the application in your browser:

```text
http://127.0.0.1:8000/
```

## 8. Deployment

iAksyon is deployed using Render and uses Supabase for its production database and report photo storage.

**Live Deployment:** https://iaksyon.onrender.com

### Production Deployment Configuration

| Configuration | Value |
|---|---|
| Hosting Platform | Render |
| Runtime | Python |
| Build Command | `bash build.sh` |
| Start Command | `gunicorn iaksyon.wsgi:application --bind 0.0.0.0:$PORT --workers 1 --timeout 60` |
| Production Database | Supabase PostgreSQL |
| File Storage | Supabase Storage |
| Static File Handling | WhiteNoise |
| Production Debug Mode | Disabled |

### Deployment Process

1. Push the latest changes to the GitHub repository.
2. Merge the approved changes into the `main` branch.
3. Render retrieves the latest commit from the connected repository.
4. Render executes the configured build command.
5. The build process installs dependencies, collects static files, and applies database migrations.
6. Gunicorn starts the Django application.
7. The updated application becomes accessible through the deployment URL.

Deployment updates should be verified after the build completes.

## 9. Test Accounts

The following section is intended for designated evaluation accounts.

**Resident Account**

- Username: test123
- Password: try_123456789

**Administrator Account**

- Username: admin_test
- Password: testing_123456789

**Note:** These accounts should be dedicated testing accounts only. Do not include personal accounts, actual administrator credentials, secret keys, or production database credentials in this repository.

## 10. Project Repository Structure

The project follows a Django-based application structure.

```text
iAksyon-Campugan-KirsteneAlyana-G7/
│
├── accounts/
│   ├── migrations/
│   ├── templates/
│   └── ...
│
├── reports/
│   ├── migrations/
│   ├── templates/
│   └── ...
│
├── iaksyon/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── ...
│
├── docs/
│   └── [SRS PDF]
│
├── static/
├── templates/
├── build.sh
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

*Note: The structure above provides an overview of the main project directories. Some files and folders may vary depending on the current implementation.*

## 11. Version Control and Branching Strategy

The project uses Git and GitHub for source code management and collaboration.

The following branching workflow is followed:

- **main** – Contains