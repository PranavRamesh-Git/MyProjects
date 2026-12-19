Bazaar | Inventory-Aware E-Commerce Platform
Bazaar is a full-stack grocery and home-store e-commerce application built with Flask, PostgreSQL and JavaScript. It combines customer shopping workflows with inventory management, transaction-safe order processing and role-based administration.

The application is containerized using Docker and has been successfully deployed on AWS using ECS Fargate, ECR, RDS and an Application Load Balancer.
Features
Customer
- User registration and login with password hashing and session-based authentication.
- Product catalogue with search, brand and category filters, sorting and pagination.
- Product details, reviews and average ratings.
- Wishlist and shopping cart management.
- Quantity updates, discounted pricing and automatic order totals.
- Checkout, order history and verified-purchase reviews.
Inventory and administration
- Availability and expiry checks for products.
- Availability indicators for products already in the cart or wishlist.
- Stock validation at checkout and automated inventory deduction after order creation.
- Admin-only access to paginated out-of-stock and expired-product listings.

TECH STACK
| Area | Technologies |
| --- | --- |
| Backend | Python, Flask, Flask Blueprints |
| Frontend | JavaScript, HTML5, CSS3, Jinja2 |
| Database | PostgreSQL, SQL, Psycopg 3 |
| Security | Session-based authentication, Werkzeug password hashing, Flask-WTF CSRF protection, role-based access |
| Testing | pytest, Flask test client, unittest.mock |
| Containerization | Docker, Docker Compose, Gunicorn |
| Cloud deployment | AWS ECR, ECS Fargate, RDS, ALB, IAM, Systems Manager Parameter Store, CloudWatch |
| Version control | Git, GitHub |

Backend Engineering Highlights

Atomic checkout and inventory consistency
Checkout is executed within a PostgreSQL transaction:
1. Lock the relevant user, cart and product rows.
2. Validate stock availability and product expiry.
3. Calculate the order total using database-backed pricing.
4. Create the order and its order items.
5. Deduct stock through a PostgreSQL trigger.
6. Clear the customer's cart and commit the transaction.
If a database operation fails, the transaction rolls back, preventing partially placed orders or incomplete inventory updates. Row-level locking helps protect against concurrent checkouts and overselling.

Relational database design
- Products, brands, categories, users, reviews, cart items, wishlists, orders and order items are modeled as related tables.
- Foreign keys, unique constraints and CHECK constraints enforce data integrity.
- SQL views provide product details, ratings, cart availability and order history.
- Generated columns calculate discounted prices and cart line totals.
- Order items record purchase details independently of future changes to the catalogue.
  
Security and API design
- Session-based authentication and role checks for protected routes.
- Password hashing and CSRF protection for state-changing requests.
- Parameterized SQL queries and server-side input validation.
- HTML escaping and image URL validation on the client.
- REST-style JSON endpoints and appropriate HTTP status codes.
- Environment-based configuration and AWS-managed secret storage.


## OUTPUT SCREENSHOTS

<img width="2941" height="1769" alt="image" src="https://github.com/user-attachments/assets/6043a7ce-3056-4301-84ff-678dbefb7e1e" />


<img width="2940" height="1743" alt="image" src="https://github.com/user-attachments/assets/f377c8ac-1892-4f3c-9d7a-55d8c0772c6a" />


<img width="2940" height="1660" alt="image" src="https://github.com/user-attachments/assets/028279fa-e198-492c-bb58-bc166938e7ce" />


<img width="2940" height="1768" alt="image" src="https://github.com/user-attachments/assets/caa19a67-ca6e-47b4-a06a-86d0f9e290d0" />


<img width="2940" height="1659" alt="image" src="https://github.com/user-attachments/assets/094a37f7-cd73-4313-9f0e-c2dc330e3d8f" />


## ADMIN VIEW 

<img width="2940" height="1697" alt="image" src="https://github.com/user-attachments/assets/9008cd97-b883-43f3-bd83-cd95447d7e36" />


<img width="2940" height="1672" alt="image" src="https://github.com/user-attachments/assets/0eda2c5d-afcd-4338-8f78-4222d750b7c1" />


<img width="2940" height="1666" alt="image" src="https://github.com/user-attachments/assets/6a24a901-f2d8-49a4-b886-a76e22d42ddd" />




