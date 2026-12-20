# BOOKWORM — Book Discovery & Reading Tracker
Bookworm
A full-stack personal reading tracker built with React, Flask, PostgreSQL and Redis. Bookworm integrates with the Google Books API to help readers discover books, manage a personal bookshelf and track their reading progress.

The project demonstrates REST API development, session-based authentication, relational database design, caching, rate limiting, automated testing and containerized application delivery.
Features
Book discovery and personal library
- Search for books and authors through the Google Books API.
- Sort search results by relevance or publication date.
- View book covers, authors, publication dates and descriptions.
- Save books to a personal bookshelf and remove them when needed.
- Update reading statuses, including On My Books, On Reading List, Currently Reading, Finished, Dropped and Rereading.
- Prevent duplicate book entries and keep reading statuses specific to each user.

Authentication and application security
- User registration and login using username, email or phone number.
- Password validation and secure password hashing with Werkzeug.
- Session-based authentication with session expiration and logout.
- CSRF protection for form submissions and authenticated API requests.
- User-scoped database queries for personal bookshelf operations.
- Email-based password recovery using hashed, expiring reset tokens.
- Parameterized SQL queries and server-side input validation.
- Redis-backed rate limiting for request throttling.

Performance and reliability
- Redis caching of Google Books search results, with a 10-minute cache timeout.
- HTTP request timeouts and retry handling for transient external API failures.
- JSON error responses and appropriate HTTP status codes.
- Application logging for external API and database failures.
- Automated unit, route and integration tests using pytest.



Technology Stack
| Layer | Technologies |
| --- | --- |
| Frontend | React, Vite, JavaScript, HTML, CSS |
| Backend | Python, Flask, REST APIs |
| Database | PostgreSQL, psycopg, SQL |
| Caching | Redis, Flask-Caching |
| Rate limiting | Flask-Limiter, Redis |
| Authentication | Flask sessions, Werkzeug, Flask-WTF |
| External integration | Google Books API, Requests |
| Email | SMTP, Python smtplib |
| Testing | pytest, unittest.mock, Flask test client |
| Deployment tooling | Docker, Docker Compose, Gunicorn |



Getting Started
Prerequisites
- Python 3 and pip
- Node.js and npm
- PostgreSQL
- Redis
- Google Books API key
- SMTP credentials for password recovery
1. Clone the project
git clone https://github.com/PranavRamesh-Git/MyProjects.git
cd MyProjects/BOOKWORM
2. Create the Python environment
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
On Windows PowerShell, activate the environment using .venv\Scripts\Activate.ps1.
3. Configure environment variables
Create a private .env file or copy the project's environment template if available.
FLASK_SECRET_KEY=replace-with-a-random-secret
GOOGLE_BOOKS_API_KEY=your-google-books-api-key

RATELIMIT_STORAGE_URI=redis://localhost:6379/0
CACHE_REDIS_URL=redis://localhost:6379/1

SMTP_HOST=smtp.example.com
SMTP_PORT=465
SMTP_USERNAME=your-smtp-username
SMTP_PASSWORD=your-smtp-password
MAIL_FROM=books@example.com
Configure the PostgreSQL connection using the variable names expected by db.py. Use localhost and the actual PostgreSQL port for local development.

Keep API keys, passwords and secret keys out of version control. Generate a strong Flask secret using python3 -c "import secrets; print(secrets.token_hex(32))".
4. Initialize PostgreSQL
Create a database named bookworm and apply the schema to a new, empty database:
psql -h localhost -U your_database_user -d bookworm -v ON_ERROR_STOP=1 -f schema.sql
Bookworm retrieves metadata from Google Books and creates records as users save books. No category or genre seed data is required.
5. Build the React frontend
cd frontend
npm ci
npm run build
cd ..
The build generates frontend/dist, which Flask serves on the authenticated home page.
6. Start Flask
Ensure PostgreSQL and Redis are running, then execute:
flask --app app run
Open http://localhost:5000/bookworm/login.


Running with Docker Compose
The containerized setup uses a multi-stage Docker build for the React frontend and Python backend. Gunicorn serves Flask, while PostgreSQL and Redis run as separate services.

Configure Docker environment
Set the environment file or environment variables referenced by compose.yaml. Use Docker service names rather than localhost for connections between containers.

| Service | Local development | Docker Compose |
| --- | --- | --- |
| PostgreSQL | `localhost:5432` (or local configured port) | `db:5432` |
| Redis rate limiter | `redis://localhost:6379/0` | `redis://redis:6379/0` |
| Redis cache | `redis://localhost:6379/1` | `redis://redis:6379/1` |



These Docker hostnames assume the Compose services are named db and redis. The Compose PostgreSQL credentials must match the Flask database configuration.

Build and initialize
docker compose config --quiet
docker compose up -d db redis

For a new, empty database, wait until PostgreSQL is ready, then initialize the schema:
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U bookworm -d bookworm < schema.sql

Adjust the database name and username if the Compose configuration differs. Skip manual initialization if the schema has already been applied.
docker compose up -d --build
docker compose ps

Open http://localhost:5000/bookworm/login if the web service publishes port 5000.

Verify services and inspect logs
docker compose exec redis redis-cli ping
docker compose logs -f web

Stop the application while keeping persisted data:
docker compose down
Do not use docker compose down -v unless you deliberately want to remove the application's Compose-managed volumes and their data.

Project Structure

## Project Structure

```text
BOOKWORM/
├── app.py                  # Flask application and API routes
├── db.py                   # PostgreSQL connections
├── caching.py              # Cache initialization
├── rate_limiting.py        # Request throttling
├── email_utils.py          # SMTP password reset emails
├── schema.sql              # Database schema and views
├── requirements.txt        # Python dependencies
│
├── templates/              # Authentication and reset pages
├── static/                 # Static assets
│
├── frontend/               # React / Vite application
│   ├── src/
│   ├── public/
│   └── package.json
│
├── tests/                  # Automated backend tests
│   ├── conftest.py          # Shared pytest fixtures
│   ├── test_auth.py
│   ├── test_authorization.py
│   ├── test_dbcrud.py
│   └── ...
│
├── Dockerfile              # Multi-stage application build
├── compose.yaml            # Container orchestration
├── .dockerignore
├── .gitignore
└── README.md
```

Engineering Concepts Demonstrated
- Full-stack application development with React and Python
- REST API design and HTTP response handling
- Session authentication, CSRF protection and resource ownership
- SQL joins, normalized relational relationships and database constraints
- Duplicate prevention through conflict-handling inserts
- External API integration, caching and retry handling
- Rate limiting and application logging
- Unit testing, mocking and integration testing
- Multi-stage Docker builds, service discovery and persistent database storage
