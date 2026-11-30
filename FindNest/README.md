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
