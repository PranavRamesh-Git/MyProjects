STUDENT360 — Student Management & Academic Analytics Dashboard

STUDENT360 is a full-stack student information and academic performance dashboard built with Python, Flask, PostgreSQL, React, JavaScript, HTML, and CSS. It enables authenticated teachers to explore student records for their assigned sections and analyze academic performance across grades and sections.

The application combines a Flask REST-style API, PostgreSQL queries and views, and a React frontend for interactive search, student profiles, marksheets, and academic analytics.
Key Features
Student Profiles & Marksheets
- Teacher login with password verification and Flask session-based authentication.
- Section-based authorization: teachers can access student profiles only for their assigned sections.
- Student search and class filtering with responsive React components.
- Student profile details displayed in an interactive modal.
- Student marksheets with assessment scores, subject-level results, and aggregate performance information.
Academic Analytics
- Grade-wide academic performance overview across all sections.
- Section-specific performance analytics for individual classes.
- Highest, lowest, and average performance statistics.
- Subject-wise performance breakdowns and ranked student lists.
- School-wide analytics access for authenticated teachers, independent of their assigned profile sections.
Security & Reliability
- Password hashing and verification using Werkzeug.
- Flask session management and server-side authorization checks.
- CSRF protection for form submissions and React POST requests using Flask-WTF.
- JSON API error responses and client-side loading/error states.
- Automated API testing with pytest, including class-access and analytics tests.
Tech Stack
Layer	Technologies
Backend	Python, Flask
Frontend	React, JavaScript, Vite, HTML, CSS
Database	PostgreSQL, psycopg 3, SQL, views
Authentication & Security	Flask sessions, Werkzeug password hashing, Flask-WTF CSRF
Testing	pytest, Flask test client
Containerization  Docker, Docker Compose, Gunicorn 
Version Control	Git, GitHub

## OUTPUT SCREENSHOTS
** LOGIN 

<img width="2941" height="1675" alt="image" src="https://github.com/user-attachments/assets/3b804b15-0d4e-4632-b959-c9d4f3bb7c4e" />


** STUDENT DASHBOARD OF CLASSES THE TEACHER HANDLES 

<img width="2940" height="1670" alt="image" src="https://github.com/user-attachments/assets/7a19ac1a-41bf-4fac-ae73-91f18d760f35" />


<img width="2940" height="1670" alt="image" src="https://github.com/user-attachments/assets/4654ba70-ac31-48c0-8899-54392bcccb8b" />


<img width="2940" height="1670" alt="image" src="https://github.com/user-attachments/assets/d9b1a5a9-4084-4278-afd8-1b10f0f25cfd" />


<img width="2940" height="1670" alt="image" src="https://github.com/user-attachments/assets/e492c504-81ce-48df-b005-9ef7d04b4a35" />


<img width="2940" height="1670" alt="image" src="https://github.com/user-attachments/assets/22268c44-1880-4a42-9e46-5daf6235672f" />


** OVERALL ANALYTICS  OF  ALL CLASSES OF THE SCHOOL ACCESSIBLE TO ALL TEACHERS


<img width="2940" height="1670" alt="image" src="https://github.com/user-attachments/assets/8699e013-7424-4ad9-b86d-613b7445af62" />


** OVERALL CLASS ANALYTICS WITH OVERALL RANKING 


<img width="2940" height="1670" alt="image" src="https://github.com/user-attachments/assets/491b3872-ea18-470c-81c9-303a828b35c2" />



<img width="2940" height="1670" alt="image" src="https://github.com/user-attachments/assets/7eddf716-1a44-4782-9b60-32e0288c3cae" />



** SECTION WISE ANALYTICS  WITH RESPECTIVE RANKING OF STUDENTS WITHIN THE SECTION


<img width="2940" height="1670" alt="image" src="https://github.com/user-attachments/assets/6d8e43a5-7654-4115-a38c-d7d16cb054bf" />



<img width="2940" height="1670" alt="image" src="https://github.com/user-attachments/assets/54a5de7f-51e7-4bbe-9c87-8d9900f5d7af" />




