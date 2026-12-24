# OrgView — Employee & Organization Intelligence Portal

OrgView is a full-stack HR and recruitment management application built with Django. It centralizes employee records, organizational structures, job openings, candidate applications and workforce analytics in a single web portal.

The project combines PostgreSQL for structured organizational data with MongoDB for candidate application documents, using Django REST Framework (DRF) to deliver detailed employee and job-opening information to the frontend.

## Features

### Employee Directory

- Create, view, update and delete employee records.
- Search employees by name or email.
- Filter by department, location, designation, team and employment status.
- Sort by name or joining date and navigate paginated results.
- Maintain employee skills, reporting relationships and organizational information.
- Display detailed profiles in asynchronous modals using REST APIs.

### Recruitment & Application Management

- Create, edit and delete job openings with required and preferred skills, qualifications, responsibilities, experience ranges and compensation details.
- Filter job postings by department, location, role, team, status and skills.
- Accept candidate applications through job-specific application URLs.
- Collect personal information, education, work experience and resume uploads using Django forms and formsets.
- Associate applications with job openings in MongoDB and check for previous submissions.
- View application responses grouped by job opening and download resumes through a Django file-response endpoint.

### Workforce Analytics

- Department- and team-level employee distribution.
- Active and inactive employee counts.
- Employee skill distribution and joining-year trends.
- Department-wise job posting counts.
- Location-based analytics using Django ORM aggregations and Chart.js visualizations.

### Authentication

- Session-based login and logout using Django's built-in authentication views.
- CSRF-protected HTML form submissions.
- Authentication and authorization test scenarios. Fine-grained HR and recruiter permissions are a planned enhancement.

## Technology Stack

| Layer | Technologies |
| --- | --- |
| Backend | Python, Django |
| REST APIs | Django REST Framework |
| Relational database | PostgreSQL, Django ORM |
| Document database | MongoDB, PyMongo |
| Frontend | HTML5, CSS3, JavaScript, Django Templates |
| Data visualization | Chart.js |
| Authentication | Django Auth, session authentication |
| Testing | Django TestCase, DRF APITestCase, unittest.mock, pytest, pytest-django |

## Architecture

```mermaid
flowchart TD
    A[Browser - HTML, CSS, JavaScript, Chart.js] --> B[Django URLs and Views]
    B --> C[Django ORM]
    B --> D[DRF Serializers and API Views]
    D --> C
    C --> E[(PostgreSQL)]
    B --> F[PyMongo]
    F --> G[(MongoDB Applications)]
    B --> H[Private Resume Storage]
```

- **PostgreSQL:** employees, departments, teams, locations, job roles, skills, job openings and authentication records.
- **MongoDB:** candidate applications with nested personal, education and work-experience data, linked to PostgreSQL job-opening IDs.
- **File storage:** resumes are stored separately; MongoDB documents retain file references.
- **Django ORM:** relational constraints, foreign keys, many-to-many relationships, self-referential employee managers and query optimization using `select_related()` and `prefetch_related()`.

## Project Structure

```text
OrgView/
├── config/
│   ├── settings.py
│   └── urls.py
├── orgview/
│   ├── migrations/
│   ├── models.py
│   ├── views.py
│   ├── serializers.py
│   ├── forms.py
│   ├── application_forms.py
│   ├── application_views.py
│   ├── mongodb.py
│   ├── urls.py
│   ├── templates/orgview/
│   ├── static/orgview/
│   └── tests/
│       ├── test_emp_models.py
│       ├── test_jobopenings_model.py
│       ├── test_views.py
│       ├── test_searchfilters.py
│       ├── test_forms.py
│       ├── test_api.py
│       ├── test_analytics.py
│       ├── test_applications_mongodb.py
│       ├── test_auth.py
│       ├── test_authorization.py
│       ├── test_employee_pytest.py
│       └── conftest.py
├── manage.py
└── pytest.ini
```

## Getting Started

### Prerequisites

- Python (compatible with the project's Django version)
- PostgreSQL
- MongoDB

From the directory containing `manage.py`:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the project's dependencies from its requirements file, if present:

```bash
pip install -r requirements.txt
```

If no requirements file has been generated, install the development dependencies:

```bash
pip install django djangorestframework "psycopg[binary]" pymongo python-dotenv
pip install pytest pytest-django pytest-cov
```

### Configuration

Create a PostgreSQL database and configure the database connection in `config/settings.py`. Use a local MongoDB instance or a development MongoDB database.

The following is an example local `.env` configuration. Match the variable names and values to the project's settings:

```dotenv
DJANGO_SECRET_KEY=replace-with-a-private-development-secret
DB_NAME=orgview
DB_USER=postgres
DB_PASSWORD=replace-with-your-password
DB_HOST=localhost
DB_PORT=5432
MONGO_URI=mongodb://localhost:27017
MONGO_DB_NAME=orgview
```

Ensure `settings.py` loads the MongoDB connection values into `MONGO_URI` and `MONGO_DB_NAME`, and defines `PRIVATE_MEDIA_ROOT` as a writable directory outside publicly served static/media paths. Do not commit real credentials, uploaded resumes or database backups to GitHub.

### Initialize and Run

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

Create synthetic organization and employee data using the available management interface or the Django shell. Do not use real employee or candidate data for a public demonstration.

## Key Routes

| Method | Endpoint | Description |
| --- | --- | --- |
| GET, POST | `/login/` | User authentication |
| POST | `/logout/` | End the authenticated session |
| GET | `/employees/` | Employee directory |
| GET, POST | `/employees/add/` | Create employee |
| GET, POST | `/employees/<pk>/edit/` | Update employee |
| GET, POST | `/employees/<pk>/delete/` | Confirm and delete employee |
| GET | `/api/emp/<id>/` | Employee detail API |
| GET | `/openPositions/` | Job openings |
| GET | `/api/jobOpening/<id>/` | Job-opening detail API |
| GET, POST | `/jobs/<job_id>/apply/` | Candidate application form |
| GET | `/responses/<job_id>/` | Responses for a job |
| GET | `/responses/<application_id>/resume/` | Resume download |
| GET | `/analytics/` | Workforce analytics dashboard |

## Testing

The project includes automated tests for model relationships and constraints, form validation, CRUD operations, search and filtering, REST responses, analytics, authentication, application submissions and resume downloads.

MongoDB operations and resume storage are mocked in application tests to avoid writing to real collections or applicant files.

```bash
# Django class-based test suite
python manage.py test orgview.tests -v 2

# Individual test module
python manage.py test orgview.tests.test_applications_mongodb -v 2

# pytest and pytest-django
python -m pytest -v

# Coverage
python -m pytest --cov=orgview --cov-report=term-missing
```

Authorization tests are intended to be run against the corresponding protected views once their access-control policies are in place. Django tests isolate the SQL test database; external services must be mocked or separately configured for testing.

## SCREENSHOTS OF THE WORKING APPLICATION

<img width="2496" height="1089" alt="image" src="https://github.com/user-attachments/assets/7d5612f8-91ab-45b6-a458-bd354b4b58c0" />


<img width="2940" height="1912" alt="image" src="https://github.com/user-attachments/assets/014113f6-65f8-48da-90e6-f07988cadd33" />


<img width="1108" height="944" alt="image" src="https://github.com/user-attachments/assets/37e47b11-8ac4-41fe-a2e1-f82fe653ee06" />


<img width="2940" height="1912" alt="image" src="https://github.com/user-attachments/assets/c7f38c64-c6a3-4f25-89f9-aaf66f8f2b47" />


<img width="1062" height="1590" alt="image" src="https://github.com/user-attachments/assets/93717ebb-0ab1-40d8-979b-718b491a0835" />


<img width="2940" height="1912" alt="image" src="https://github.com/user-attachments/assets/0e5bc2c1-9ec8-4900-8c27-6ae746e1b0f4" />


<img width="2198" height="1638" alt="image" src="https://github.com/user-attachments/assets/2fbc4238-0c7a-4dd1-b3b2-97b097b2bf53" />


<img width="2940" height="1912" alt="image" src="https://github.com/user-attachments/assets/560d7147-1602-4d07-a524-d1b5ee58d4ef" />


<img width="1970" height="1682" alt="image" src="https://github.com/user-attachments/assets/f24171ca-446b-4c54-b44a-9fe77d66d24e" />


<img width="1899" height="1657" alt="image" src="https://github.com/user-attachments/assets/8840951c-36c3-4f05-9e86-2ad5a45df098" />


<img width="684" height="1510" alt="image" src="https://github.com/user-attachments/assets/5e0f297b-cf52-483d-92ce-5b42fdc96d1f" />


<img width="993" height="1622" alt="image" src="https://github.com/user-attachments/assets/b4717105-6dd5-4d5b-95b6-f63826b45e9a" />


<img width="989" height="1700" alt="image" src="https://github.com/user-attachments/assets/66c26d1a-a65b-4979-bf43-71645165e6d1" />






