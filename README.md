# 37 Vibes — E-Commerce System

CSE301 — Team Software Engineering Project
University of Kurdistan Hewlêr
Academic Year 2026–2027

## Project Overview

37 Vibes is an e-commerce web application for browsing
and purchasing electronic products, managing inventory,
tracking orders and monitoring sales.

The system follows the MVC architectural approach using
Django's Model-Template-View implementation.

## Team Members

| Member | Role |
|---|---|
| Mohammed Haval | Product Owner |
| Aya Sarkar | Scrum Master |
| Mohammed Mohammed Mustafa | Developer |
| Zhira Falah | Developer |
| Bawan Ali | Developer |

## Technologies

- Python 3.13
- Django 6.1
- Django REST Framework 3.18
- SQLite
- HTML5 and CSS3
- Git and GitHub

## Features

- Product browsing and keyword search
- Shopping cart and stock validation
- Customer registration and authentication
- Simulated payment and checkout
- Customer order history
- Staff order management
- Validated order status transitions
- Customer order notifications
- Inventory management
- Automatic low-stock alerts
- Sales analytics dashboard
- Role-based access control

## Installation

Clone the repository:

```powershell
git clone https://github.com/M7mdKurd/EcommerceSE-PR.git
cd EcommerceSE-PR
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Environment Configuration

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Generate a local Django secret key:

```powershell
.\.venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Replace the placeholder SECRET_KEY in .env with the generated
key. Keep DEBUG=True for local development only.

Never commit the .env file.

## Database Setup

Apply database migrations:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
```

Create an administrator account:

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

Populate the store with sample products:

```powershell
.\.venv\Scripts\python.exe manage.py seed_store
```

Product seeding requires an internet connection.

## Running the Application

```powershell
.\.venv\Scripts\python.exe manage.py runserver
```

Open http://127.0.0.1:8000/

## Application Pages

| Page | URL |
|---|---|
| Storefront | / |
| Shopping Bag | /bag/ |
| Login | /account/login/ |
| Registration | /account/register/ |
| Order History | /orders/ |
| Checkout | /checkout/ |
| Sales Dashboard | /management/dashboard/ |
| Order Management | /management/orders/ |
| Inventory Management | /management/inventory/ |
| Stock Alerts | /management/stock-alerts/ |
| Administration | /admin/ |

Management pages require staff permissions.

## Simulated Payment

Use the following demonstration payment code:

DEMO-APPROVED

The application does not process real financial transactions
or store real payment card information.

## Order Lifecycle

Pending -> Confirmed -> Processing -> Shipped -> Delivered

Cancellation is permitted before shipping.
Invalid backward transitions are rejected.

## Low-Stock Rules

- 0 units: Out of stock
- 1–4 units: Low stock
- 5 or more units: Healthy stock

## Automated Testing

Run the complete test suite:

```powershell
.\.venv\Scripts\python.exe manage.py test
```

Run detailed tests:

```powershell
.\.venv\Scripts\python.exe manage.py test -v 2
```

The test suite covers search, authentication, shopping cart,
checkout, order management, notifications, inventory,
stock alerts and cross-module integration.

## Project Structure

- Ecommerce_Project/ — Project configuration
- products/ — Product catalog and inventory
- cart/ — Shopping cart functionality
- orders/ — Checkout, orders and sales dashboard
- users/ — Customer authentication
- auth/ — Authentication API
- docs/ — Project documentation

## Coding Standards

See CODING_STANDARD.md for coding conventions,
architecture guidelines and development practices.

## Known Limitations

- Payment processing is simulated.
- SQLite is used for local development.
- Notifications are delivered within the application.
- Production availability and performance targets have
  not been formally measured.
- Simultaneous checkout concurrency requires further testing.

## Development Workflow

Development is organized through feature branches,
pull requests, code reviews and automated testing.

## Acknowledgements

Sample product information and images are used for
educational demonstration purposes.

See docs/asset-sources.md for asset attribution.

Developed for the CSE301 Team Software Engineering Project.