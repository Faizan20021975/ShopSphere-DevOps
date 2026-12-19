# S&F Apparel

S&F Apparel is a full-stack e-commerce and order-management application built with React, Django REST Framework and PostgreSQL. It includes a responsive storefront, JWT authentication, secure server-side checkout, inventory control, order tracking, reviews, wishlists and a role-protected admin dashboard.

## Live Demo

[View S&F Apparel Live](https://shopsphere-store-gamma.vercel.app)

## Features

- Product catalog with search, category filters and sorting
- User registration, JWT login and automatic token refresh
- Admin/User role-based authorization enforced by the backend
- Cart quantity and inventory validation
- Address management and cash-on-delivery checkout
- Atomic order creation with database row locking
- Order history, cancellation and visual delivery tracking
- Product ratings, reviews and wishlists
- Admin product CRUD, stock control, order updates and statistics
- PostgreSQL support with SQLite fallback for quick local setup

## Stack

- Frontend: React, React Router, Axios, Lucide React, custom responsive CSS
- Backend: Python, Django, Django REST Framework, Simple JWT
- Database: PostgreSQL in production; SQLite development fallback

## Project map

### Frontend (`client/`)

- `storefront.html` — The storefront's source HTML, including its page title and React mount point. Vite serves it at `/` during development and emits `dist/index.html` for standard static hosting.
- `src/main.jsx` — Starts React and wraps the app with routing, authentication, and cart state.
- `src/App.jsx` — Defines the page routes and the shared header and footer.
- `src/pages/` — Full pages, such as the storefront, product details, cart, checkout, and admin dashboard.
- `src/components/` — Reusable interface pieces used across pages.
- `src/context/` — Shared authentication and shopping-cart state.
- `src/api/client.js` — Configures requests from the frontend to the Django API.
- `src/styles/app.css` — Application-wide styles and responsive layouts.
- `vite.config.js` — Vite development-server and React plugin configuration.

### Backend (`server/`)

- `manage.py` — Runs Django commands, including migrations, sample data seeding, and the development server.
- `config/` — Django project settings and top-level URL routing.
- `accounts/`, `store/`, `orders/` — Backend features for users, products, and orders.
- `store/management/commands/seed.py` — Adds 36 sample products across all categories; downloaded Unsplash images are bundled in `client/public/products/`.
- `requirements.txt` — Python packages needed by the backend.

## Run locally

### Backend

```bash
cd server
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py seed
python manage.py runserver
```

macOS/Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py seed
python manage.py runserver
```

Leaving `DB_NAME` blank uses SQLite. To use PostgreSQL, run `docker compose up -d db` in the project root and set:

```env
DB_NAME=shopsphere
DB_USER=shopsphere
DB_PASSWORD=shopsphere
DB_HOST=localhost
DB_PORT=5432
```

### Frontend

Open a second terminal:

```bash
cd client
npm install
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
npm run dev
```

macOS/Linux:

```bash
cp .env.example .env
npm run dev
```

Open `http://localhost:5173`. Sign in with the Django superuser to access `/admin` in the React application.

## API overview

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/api/auth/register/` | Create user |
| POST | `/api/auth/login/` | Receive JWT tokens |
| GET/POST | `/api/products/` | Browse or create products |
| GET/PATCH/DELETE | `/api/products/:id/` | Product detail/admin management |
| GET/POST | `/api/cart/` | Read or add cart items |
| PATCH/DELETE | `/api/cart/:id/` | Update or remove cart item |
| POST | `/api/checkout/` | Create an order safely |
| GET | `/api/orders/` | User order history |
| PATCH | `/api/orders/:id/cancel/` | Cancel eligible order |
| GET | `/api/admin/orders/` | Admin order list |
| PATCH | `/api/admin/orders/:id/status/` | Update delivery status |

## Security design

- Prices and totals are calculated only by the backend.
- Product rows are locked during checkout to prevent overselling.
- Admin permissions are checked on every protected API.
- Passwords use Django's secure password hashing.
- Secrets and environment files are excluded from Git.
- Historical order items preserve the product name and price at purchase time.

## Suggested screenshots for GitHub

1. Homepage and catalog
2. Product detail
3. Cart and checkout
4. Order tracking
5. Admin dashboard

## Resume description

Developed a full-stack e-commerce platform using React, Django REST Framework and PostgreSQL. Implemented JWT authentication, role-based authorization, transactional checkout, inventory management, order tracking, REST APIs and an administrative analytics dashboard.
## Application Screenshots

### Admin Dashboard

![ShopSphere Admin Dashboard](docs/screenshots/admin-dashboard.png)

### Homepage

![ShopSphere Homepage](docs/screenshots/homepage.png)

### User Authentication

![ShopSphere Login](docs/screenshots/login.png)

### Product Catalog

![ShopSphere Product Catalog](docs/screenshots/product-catalog.png)

### Shopping Cart

![ShopSphere Shopping Cart](docs/screenshots/shopping-cart.png)

### Wishlist

![ShopSphere Wishlist](docs/screenshots/wishlist.png)

