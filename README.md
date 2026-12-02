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

### Run the automated tests

Activate the virtual environment, install the project dependencies, and run these commands from the project root.

```bash
python manage.py test
python manage.py makemigrations --check --dry-run
```

Use `python manage.py test reports.tests --verbosity 2` to see each case by name. The test command uses a disposable in-memory SQLite database, skips loading `.env`, and requires no Supabase connection or credentials. Django applies the project migrations to the test database and discards it when the run ends. The photo access case stores its fixture in memory.

The migration consistency command uses the normal application settings and may connect to the configured PostgreSQL database to check migration history. It does not apply migrations.

### PD3 coverage and results

The automated suite in [reports/tests.py](reports/tests.py) covers report validation and uploads, authentication and role boundaries, report ownership and status rules, CSRF enforcement, and the custom 404 page. All 20 tests passed, and the migration consistency check reported no changes.

| Test method | What it checks | Expected result | Actual status |
| --- | --- | --- | --- |
| `test_valid_report_creation` | Valid submission by a resident | Redirects and saves the submitted values with the signed-in resident as owner and Pending status. | Pass |
| `test_empty_required_fields` | Empty title, description, category, and location | All four fields show required errors and no report is saved. | Pass |
| `test_whitespace_only_input` | Whitespace-only required inputs | Text fields show required errors, category shows an invalid choice error, and no report is saved. | Pass |
| `test_invalid_report_category` | Category outside the allowed choices | Category shows an invalid choice error and no report is saved. | Pass |
| `test_exceeding_character_limit` | Title and location exceed their model limits | Both fields show length errors and no report is saved. | Pass |
| `test_invalid_image_upload` | A non-image file submitted as a PNG | Photo shows an invalid image error and no report is saved. | Pass |
| `test_oversized_image_upload` | A valid image larger than 5 MB | Photo shows a size error and no report is saved. | Pass |
| `test_unauthenticated_report_creation` | Anonymous POST to the creation endpoint | Redirects to login with the creation URL as the return path and saves no report. | Pass |
| `test_unauthorized_report_editing` | Direct GET and POST targeting another resident's report | Both return HTTP 404 and the report stays unchanged. | Pass |
| `test_unauthorized_report_deletion` | Direct POST targeting another resident's report | Returns HTTP 404 and keeps the report. | Pass |
| `test_unauthorized_photo_access` | Direct request for another resident's attached photo | Returns HTTP 404 for the other resident and HTTP 200 for the owner. | Pass |
| `test_unauthorized_admin_dashboard_access` | Resident requests the admin dashboard | Returns HTTP 403. | Pass |
| `test_edit_own_pending_report` | Resident edits their own pending report | Redirects to the report list and saves the edit with the same owner and status. | Pass |
| `test_delete_own_pending_report` | GET confirmation followed by a deletion POST | GET displays confirmation and keeps the report. POST deletes it and redirects. | Pass |
| `test_restricted_editing_of_in_progress_reports` | Owner attempts to edit an In Progress report | GET and POST return HTTP 404 and the report stays unchanged. | Pass |
| `test_restricted_deletion_of_resolved_reports` | Owner attempts to delete a Resolved report | GET and POST return HTTP 404 and the report stays Resolved. | Pass |
| `test_admin_report_status_update` | Admin submits a valid status update | Redirects to report management and saves In Progress. | Pass |
| `test_invalid_admin_status_update` | Admin submits an unsupported status | Displays a status error and keeps the previous status. | Pass |
| `test_csrf_protection` | Authenticated POST without a CSRF token | Returns HTTP 403 and saves no report. | Pass |
| `test_custom_404_error_page` | Unknown URL with `DEBUG=False` | Returns HTTP 404 and renders the branded `404.html` template. | Pass |

### PostgreSQL concurrency limits

SQLite does not implement PostgreSQL row locks for `select_for_update()`. The suite covers the report workflows and their access rules. Concurrent status changes, edits, and deletions require separate verification on a disposable PostgreSQL database.

## Current Limitations

- Uploaded report photos are stored in the local media directory, while report records and photo paths are stored in Supabase PostgreSQL.
- The application is currently configured for local development.
- Analytics depend on the availability of existing report data.
- Monthly trends represent report submissions rather than historical resolution activity.
- Further responsive layout refinements may be needed for additional device sizes.

## Future Enhancements

- Cloud-based photo storage
- Email and in-app notifications
- Interactive location maps
- Report resolution history
- Advanced analytics and downloadable reports
- Expanded automated test coverage
- Production deployment

iAksyon — Small actions. Lasting change.

Empowering residents and barangay officials to build better communities through technology.
