# iAksyon

**Small actions. Lasting change.**

## Project Overview

iAksyon is a web-based barangay issue reporting and management system designed to improve communication between residents and barangay officials.

The system allows residents to report community concerns such as road damage, improper garbage disposal, flooding, and damaged streetlights. Barangay officials can review submitted reports, update their status, and monitor community concerns through an analytics dashboard.

iAksyon aims to promote transparency, accountability, and active community participation through a centralized digital platform.

## Project Objectives

- Provide residents with an accessible platform for reporting community concerns.
- Allow residents to monitor the progress and status of their submitted reports.
- Help barangay officials efficiently review and manage reported issues.
- Maintain organized digital records of community concerns.
- Provide data visualizations to support informed decision-making.
- Improve communication between residents and barangay officials.

## Implemented Features

### Resident Features

- Account registration with input validation
- Secure login and logout
- Personalized resident dashboard
- View and edit personal profile
- Create and submit community reports
- Upload optional photo attachments
- View submitted reports
- Search and filter personal reports
- Edit pending reports
- Delete pending reports with confirmation
- Track report status
- View personal report statistics and resolution progress

### Admin Features

- Secure admin login and logout
- Administrative dashboard
- View reports submitted by all residents
- Search and filter community reports
- View detailed report information
- View attached report photos
- Update report status
- Monitor community report statistics
- Access an interactive analytics dashboard

### Analytics Dashboard

The analytics dashboard provides barangay officials with visual summaries of community reports.

- Total number of submitted reports
- Number of pending reports
- Number of in-progress reports
- Number of resolved reports
- Overall resolution rate
- Status distribution chart
- Reports by category chart
- Reports by location chart
- Monthly report submission trends
- Interactive chart tooltips

### User Interface

- Consistent Sunset Lavender and Terracotta color theme
- Responsive desktop, tablet, and mobile layouts
- Role-based navigation
- Interactive dashboard cards
- Visual report status indicators
- Form validation and feedback messages
- Confirmation dialogs
- Landscape-inspired authentication and dashboard illustrations

## Report Categories

The system supports the following report categories:

- Road Damage
- Garbage
- Flooding
- Streetlight
- Other

## Report Status

| Status | Description |
| --- | --- |
| Pending | The report has been submitted and is awaiting action. |
| In Progress | The report is currently being addressed. |
| Resolved | The reported concern has been resolved. |

Residents can only edit or delete their own reports while their status is Pending.

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Backend programming language |
| Django | Web application framework |
| PostgreSQL | Relational database |
| Supabase | Cloud-hosted PostgreSQL database |
| HTML | Web page structure |
| CSS | User interface styling and responsive layouts |
| JavaScript | Client-side interactions |
| Chart.js | Interactive data visualizations |
| Pillow | Image upload and validation |
| Psycopg | PostgreSQL database connectivity |
| Python-dotenv | Environment variable management |
| Git and GitHub | Version control and project collaboration |

## Database Models and Relationships

### CustomUser

The CustomUser model extends Django's built-in user model and supports resident and administrator roles.

It manages account information, authentication, contact information, and role-based access.

### Report

The Report model stores community concerns submitted by residents.

Main attributes:

- Resident
- Title
- Description
- Category
- Location
- Photo
- Status
- Date submitted
- Last updated

### Database Relationship

The system implements a one-to-many relationship between CustomUser and Report.

- One resident can submit multiple reports.
- Each report belongs to one resident.
- Report ownership is established through a foreign key.
- Reports are associated with their respective resident accounts.

## Project Directory Structure

```text
iAksyon/
├── accounts/
├── dashboard/
├── reports/
├── iaksyon/
│   ├── static/
│   │   ├── css/
│   │   └── js/
│   ├── settings.py
│   └── urls.py
├── templates/
│   ├── accounts/
│   ├── dashboard/
│   ├── layouts/
│   ├── registration/
│   ├── reports/
│   └── base.html
├── media/
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

The media directory is used for locally uploaded report photos and is excluded from version control.

## Installation and Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/alyanaiscoding/iAksyon-Campugan-KirsteneAlyana-G7.git
cd iAksyon-Campugan-KirsteneAlyana-G7
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

### 3. Activate the virtual environment

For macOS or Linux:

```bash
source .venv/bin/activate
```

For Windows:

```bash
.venv\Scripts\activate
```

### 4. Install the required dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a local `.env` file using `.env.example` as a reference.

```env
SECRET_KEY=your_generated_django_secret_key
DATABASE_URL=your_supabase_postgresql_connection_string
```

Generate a Django secret key using:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Configure a Supabase PostgreSQL database and provide its connection string in the `DATABASE_URL` environment variable.

Keep the actual `.env` file private and never commit it to GitHub.

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Create an administrator account

```bash
python manage.py createsuperuser
```

Ensure that the account is assigned the ADMIN role in the CustomUser model to access the administrative dashboard.

### 8. Run the development server

```bash
python manage.py runserver
```

Open the application in your browser:

http://127.0.0.1:8000/

## Security and Validation

The system implements the following security and validation measures:

- Django password hashing
- Session-based authentication
- Role-based access control
- Login-required protected pages
- Report ownership validation
- CSRF protection
- Required field validation
- Duplicate username and email validation
- Password validation
- Image file validation
- Maximum photo upload size of 5 MB
- Protected photo access
- Restrictions on editing and deleting non-pending reports
- Environment-based secret key and database configuration
- Exclusion of sensitive files from version control

The application uses the Asia/Manila timezone to display report timestamps in Philippine local time.

## Git Branching Strategy

The project follows a structured Git branching strategy.

| Branch | Purpose |
| --- | --- |
| main | Stable project version |
| develop | Integration and development branch |
| feature/issue-reporting | Resident report CRUD and photo attachments |
| feature/report-management | Administrative report management |
| feature/analytics-dashboard | Report statistics and data visualizations |
| feature/ui-redesign | User interface redesign and responsive improvements |

Feature branches are integrated through pull requests to maintain an organized development workflow.

## Testing and Verification

Manual functional and regression testing was conducted throughout the development process.

The following areas were tested:

- Account registration and authentication
- Resident profile management
- Report creation, viewing, editing, and deletion
- Report search and filtering
- Photo upload, replacement, and removal
- Protected photo access
- Administrative report management
- Report status updates
- Analytics calculations and chart updates
- Role-based access restrictions
- Report ownership and data isolation
- Philippine timezone display
- Responsive layout behavior

Django system checks were also performed to identify application configuration issues.

## Current Limitations

- Uploaded report photos are stored in the local media directory, while report records and photo paths are stored in Supabase PostgreSQL.
- The application is currently configured for local development.
- Analytics depend on the availability of existing report data.
- Monthly trends represent report submissions rather than historical resolution activity.
- Testing is primarily manual.
- Further responsive layout refinements may be needed for additional device sizes.

## Future Enhancements

- Cloud-based photo storage
- Email and in-app notifications
- Interactive location maps
- Report resolution history
- Advanced analytics and downloadable reports
- Automated testing
- Production deployment

iAksyon — Small actions. Lasting change.

Empowering residents and barangay officials to build better communities through technology.
