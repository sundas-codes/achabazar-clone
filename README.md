# AchaBazar Backend

Backend for **AchaBazar**, a grocery eCommerce store (KachaBazar clone).
Built with Django, Django REST Framework and SQLite.

Frontend (Next.js): https://github.com/fullstackSania/achabazar-clone

## Features

- Register, login (token based), profile with picture
- Forgot and reset password by email link
- Roles: **customer**, **employee**, **admin**
- Categories (main and sub), products with sale price, stock and sold count
- Product filters: category, search, price range, rating, discounted, sorting
- Orders for guests and logged in users, order tracking by number and phone
- Stock reduces on order and comes back when an order is cancelled
- Coupons applied on the server, discount saved with the order
- Active campaign and home page sliders
- Admin panel APIs: products, categories, orders, coupons, campaigns, attributes, sliders, users
- Dashboard with sales numbers (admin) and order and stock counts (employee)

## Roles

| Role | Can do |
|---|---|
| customer | Shop, place orders, see own orders, edit own profile |
| employee | Dashboard counts, orders, products (add, change stock only) |
| admin | Everything, including users, coupons, campaigns, sliders |

A new account is always a customer. Only an admin can make someone an employee
(Users page, or the Django admin at `/admin/`).

## Setup

You need Python 3.13 or newer.

```bash
git clone https://github.com/sundas-codes/achabazar-clone.git
cd achabazar-clone/backend

python -m venv venv
source venv/Scripts/activate      # Windows (Git Bash)
# source venv/bin/activate        # Mac / Linux

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser  # this user becomes the admin
python manage.py runserver
```

The API runs at `http://127.0.0.1:8000`.
Django admin: `http://127.0.0.1:8000/admin/`.

Product, category and slider images are saved in `backend/media/`
(not stored in git).

## Settings (environment variables)

All optional. Defaults work for local development.

| Variable | Meaning |
|---|---|
| `SECRET_KEY` | Django secret key (set your own in production) |
| `DEBUG` | `True` or `False` |
| `ALLOWED_HOSTS` | Comma separated hosts |
| `CORS_EXTRA_ORIGINS` | Extra frontend URLs allowed to call the API |
| `FRONTEND_URL` | Used in the password reset link (default `http://localhost:3000`) |
| `DEFAULT_FROM_EMAIL` | Sender of reset emails |

On a local computer, emails are not really sent. The reset link is printed in the
terminal where `runserver` is running.

## API

All endpoints with examples are in [API-LIST.md](API-LIST.md).

Login gives a token. Send it with every protected request:

```
Authorization: Token <your token>
```

## Project structure

```
backend/
  config/     settings and main urls
  users/      register, login, profile, roles, password reset, admin users
  products/   categories and products
  orders/     orders, tracking, admin orders, dashboard
  extras/     coupons, campaigns, attributes, sliders
```