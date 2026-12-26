FindNest — Community Lost & Found Management System

FindNest is a full-stack community management application built using Python, Flask, PostgreSQL, JavaScript, HTML, and CSS. It allows community members to report lost or found items, track their status, and connect with other members through a centralized platform.

The application includes role-based access, admin approval workflows, image uploads, member profiles, and search and filtering capabilities, with a focus on backend validation, database relationships, and secure user interactions.

Key Features :

## Authentication & User Management

User registration and session-based login with password hashing.

Role-based access for regular users and administrators.

Email-based password recovery using expiring, single-use reset tokens.

CSRF protection using Flask-WTF.

Community member directory with profile search and pagination.

Lost & Found Management

Report lost or found items with descriptions, categories, locations, and images.

Edit and delete personally submitted reports.

Track reported items through statuses such as PENDING, OPEN, MATCHED, RETURNED, and CLOSED.

View active reports and item history from the user dashboard.

Search and filter community reports by item type, location, status, and keywords.

Paginated item listings.

## Admin Features

Review pending lost-and-found reports.

Approve reports before they become publicly visible.

Role-based authorization for administrative actions.

## Backend & Database

PostgreSQL relational schema for users, profiles, items, categories, locations, and item images.

SQL joins and database views for retrieving consolidated item information.

Parameterized SQL queries using psycopg 3.

Server-side validation for form submissions and image uploads.

UUID-based image filenames to prevent naming collisions.

JSON API endpoint for paginated and filtered posts.

## Tech Stack

Backend: Python, Flask, psycopg 3

Database: PostgreSQL, SQL, views, joins, transactions

Frontend: HTML5, CSS3, JavaScript, Jinja2

Authentication & Security: Flask sessions, Werkzeug password hashing, Flask-WTF CSRF protection, secure password-reset tokens

Email: SMTP

## Application Workflow

A user registers and logs into FindNest.

Community members submit lost or found item reports, including item details and images.

New reports enter a pending state and are reviewed by an administrator.

Approved reports become visible in the community dashboard.

Members can search and filter reports, view profiles, and manage their own submissions.

Users can track their active reports and item history.

## Backend Concepts Implemented

REST-style endpoints and HTTP request handling

Session-based authentication and role-based authorization

Password hashing and token-based password recovery

CSRF protection

Relational database modeling and SQL joins

PostgreSQL views and transactions

Parameterized queries

File upload validation and storage

Server-side pagination, filtering, and search

JSON responses and AJAX-based data retrieval

Environment-based application configuration

## SCREENSHOTS OF THE APPLICATION

<img width="2940" height="1756" alt="image" src="https://github.com/user-attachments/assets/f3158282-5c57-42aa-b2c1-55d2f42bb3f3" />


<img width="2940" height="1758" alt="image" src="https://github.com/user-attachments/assets/b5e5ad68-903c-463e-b920-49f70f6d27c5" />


<img width="2869" height="1093" alt="image" src="https://github.com/user-attachments/assets/3b809815-6ce5-43a4-9ad4-1e493fe158ba" />


<img width="2941" height="1764" alt="image" src="https://github.com/user-attachments/assets/f7cbfebf-451c-4367-9920-c9c01d9a9195" />


<img width="2940" height="1664" alt="image" src="https://github.com/user-attachments/assets/8cb13bb8-a03a-4fbe-b126-d3fe5e0896b7" />


<img width="2940" height="1770" alt="image" src="https://github.com/user-attachments/assets/a9a225a8-15e1-4b30-ac79-8af620ea466f" />


<img width="1893" height="1381" alt="image" src="https://github.com/user-attachments/assets/a7f1e716-77ee-4775-8cd6-afcff514f6ee" />


<img width="2940" height="1751" alt="image" src="https://github.com/user-attachments/assets/f334bc5a-4411-43de-81e9-8404c1eceb10" />


<img width="2940" height="1668" alt="image" src="https://github.com/user-attachments/assets/ea651b98-4275-433e-b469-eb6d1afdae23" />
