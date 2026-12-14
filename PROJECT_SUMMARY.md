# Intelligent Warehouse and Order Fulfillment Optimization System

## 1. Project overview

This repository is a full-stack warehouse-management application.

- **Frontend:** Angular standalone application
- **Backend:** FastAPI REST API
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy
- **Database migrations:** Alembic
- **Authentication:** JWT bearer tokens
- **Main features:**
  - Organization/tenant support
  - Admin, warehouse manager, inventory staff, fulfillment staff, and customer roles
  - Warehouse and product management
  - Inventory CRUD
  - Customer order creation
  - Order status state machine
  - Atomic stock reservation
  - Reservation release on cancellation
  - Greedy warehouse allocation
  - Split allocation fallback
  - Angular role-based navigation

The frontend runs on `http://localhost:4200`, while the backend is configured for `http://localhost:8000`.

## 2. Repository structure

```text
repository/
|-- FastApi/
|   |-- app/
|   |   |-- api/
|   |   |-- core/
|   |   |-- db/
|   |   |-- models/
|   |   |-- schemas/
|   |   `-- services/
|   |-- migrations/
|   |-- .env
|   |-- .gitignore
|   |-- alembic.ini
|   |-- requirements.txt
|   `-- seed_roles.py
|-- Angular/
|   |-- src/app/
|   |-- public/
|   |-- package.json
|   |-- angular.json
|   `-- README.md
`-- .gitignore
```

Generated folders such as `Angular/node_modules`, `Angular/dist`, `Angular/.angular`, and Python `__pycache__` folders are not source code and should generally be excluded or ignored.

## 3. Technology stack

### Backend

- FastAPI `0.165.0`
- Uvicorn
- Pydantic 2 and `pydantic-settings`
- SQLAlchemy
- PostgreSQL/psycopg
- PyJWT
- Pwdlib password hashing
- Alembic
- Python 3.11/3.14 files are visible in the cache, but no explicit minimum Python version is documented

### Frontend

- Angular `22.3.0`
- Angular Router
- Angular standalone components
- Angular HttpClient
- RxJS `7.8`
- Angular CDK and Angular Material
- TypeScript `6.0.2`
- Vitest and jsdom
- SCSS/CSS

## 4. Backend entry point

### `FastApi/app/main.py`

Creates the FastAPI application and registers all API routers:

- Health
- Authentication
- Reservations
- Warehouses
- Products
- Inventory
- Orders
- Allocation

It enables CORS only for `http://localhost:4200`, permits credentials and all methods/headers for that origin, and adds a custom Swagger/OpenAPI Bearer JWT security scheme.

Main endpoints:

- `GET /health`
- `GET /api/health` through the health router
- Authentication routes
- `/admin`
- `/reservations`
- `/warehouses`
- `/products`
- `/inventory`
- `/orders`
- `/allocation`

### `FastApi/app/core/config.py`

Uses `BaseSettings` and Pydantic settings.

Configuration fields:

- `APP_NAME`
- `APP_VERSION`
- `DEBUG`
- `DATABASE_URL`
- `SECRET_KEY`
- `ALGORITHM`
- `ACCESS_TOKEN_EXPIRE_MINUTES`

It resolves `.env` from `FastApi/.env` and ignores extra environment variables.

### `FastApi/app/core/security.py`

Handles passwords and JWTs:

- `hash_password(...)` hashes passwords using Pwdlib's recommended hasher
- `verify_password(...)` verifies a plaintext password
- `create_access_token(...)` creates a JWT with `sub`, `exp`, and `iat`
- `decode_access_token(...)` verifies a JWT using the configured secret and algorithm

JWTs contain the user ID, tenant ID, and role names. The token requires `exp` and `sub` claims.

### `FastApi/app/db/database.py`

Creates a SQLAlchemy engine using `DATABASE_URL`, enables `pool_pre_ping`, and creates `SessionLocal`.

`get_db()` is a FastAPI dependency that creates a database session and closes it after request completion.

### `FastApi/app/db/base.py`

Defines the SQLAlchemy `DeclarativeBase` class from which all models inherit.

## 5. Authentication and authorization

### `FastApi/app/api/dependencies.py`

Uses FastAPI's `HTTPBearer` scheme.

`get_current_user`:

1. Requires a Bearer token
2. Decodes and verifies the JWT
3. Extracts `sub` as the user ID
4. Loads the active user
5. Queries the user's roles
6. Adds `user.roles` dynamically

`require_roles(*allowed_roles)` is a dependency factory used to restrict endpoints to selected roles.

### `FastApi/app/api/auth.py`

The `/auth` router implements:

- `POST /auth/register/admin`
- `POST /auth/register/customer`
- `POST /auth/login`
- `GET /auth/me`

The `/admin` router implements:

- `POST /admin/create-staff`

Admin registration creates a tenant/organization and requires a hard-coded admin key in this implementation. Customer registration assigns the `Customer` role. Staff creation assigns a selected role and the same tenant as the current admin.

Roles are expected to be seeded before registration/login. The seeded roles are:

- `Admin`
- `Customer`
- `Warehouse Manager`
- `Inventory Staff`
- `Order Fulfillment Staff`

### `FastApi/seed_roles.py`

Idempotently inserts the five role records into the `roles` table. Run from the FastApi directory with:

```bash
python seed_roles.py
```

## 6. Backend Pydantic schemas

The `schemas` package defines API request and response data shapes.

### `authentication.py`

Defines admin, customer, staff, login request, login response, and user response models.

### `warehouse.py`

Defines warehouse create, update, and response models.

### `product.py`

Defines product create, update, and response models.

### `inventory.py`

Defines:

- Stock add request
- Stock quantity update request
- Inventory summary response
- Inventory detail response containing joined warehouse/product names

### `order.py`

Defines order item requests, order creation, status updates, order responses, order detail responses, and order event responses.

### `reservation.py`

Defines reservation requests and reservation status/detail responses.

### `allocation.py`

Defines per-product allocation details and the complete allocation result response.

## 7. SQLAlchemy database models

### Multi-tenant identity

- `Tenant`: Organization/tenant name and active/inactive status
- `Role`: Available role names and descriptions
- `User`: Login identity, tenant, password hash, and active status
- `UserRole`: Many-to-many relationship between users and roles

### Warehouses and products

- `Warehouse`: Warehouse name, address, tenant, and status
- `Product`: SKU, name, description, unit price, and tenant
- `Location`: Geographic/logical location with latitude and longitude
- `RouteEdge`: Directed route between locations, including distance and blocked status

### Inventory

- `Inventory`: Available and reserved quantity for one warehouse/product pair
- A unique constraint prevents duplicate rows for the same warehouse/product pair
- Check constraints prevent negative available and reserved quantities

### Orders

- `Order`: Customer, warehouse, status, priority, idempotency key, and timestamps
- `OrderItem`: Product, quantity, unit price, and parent order
- `OrderEvent`: Audit trail entry for an order
- `Payment`: Payment attempt, amount, status, and transaction reference

### Fulfillment

- `Reservation`: Stock locked against an order/inventory row
- `FulfillmentTask`: Task, order, warehouse, assignee, type, status, and timestamps

### Operational data

- `AuditLog`: Tenant-scoped user action audit records

`app/models/__init__.py` imports every model so SQLAlchemy/Alembic can discover metadata.

## 8. API routers

### `FastApi/app/api/health.py`

Provides health-check functionality in addition to the simple `GET /health` defined in `main.py`.

### `FastApi/app/api/auth.py`

Registration, login, current-user lookup, and staff creation.

### `FastApi/app/api/warehouse.py`

Warehouse CRUD:

- `POST /warehouses/`
- `GET /warehouses/`
- `GET /warehouses/{warehouse_id}`
- `PUT /warehouses/{warehouse_id}`
- `DELETE /warehouses/{warehouse_id}`

Only admins create/delete warehouses. Admin and warehouse-manager roles can list or view them. Results are tenant-scoped.

### `FastApi/app/api/product.py`

Product CRUD:

- `POST /products/`
- `GET /products/`
- `GET /products/{product_id}`
- `PUT /products/{product_id}`
- `DELETE /products/{product_id}`

Admin creates/deletes/updates products. Warehouse managers and inventory staff can list and view products. SKU uniqueness is enforced per tenant.

### `FastApi/app/api/inventory.py`

Inventory endpoints:

- `POST /inventory/` - add stock or increase an existing row
- `GET /inventory/` - list tenant inventory
- `GET /inventory/warehouse/{warehouse_id}` - list stock for a warehouse
- `GET /inventory/{inventory_id}` - get one inventory row
- `PUT /inventory/{inventory_id}` - set available quantity
- `DELETE /inventory/{inventory_id}` - delete only when not reserved

Admin, warehouse manager, and inventory staff are allowed. Admin-only deletion rejects inventory with active reservations.

### `FastApi/app/api/order.py`

Order endpoints:

- `POST /orders/` - place a customer/admin order
- `GET /orders/` - list orders based on role
- `GET /orders/{order_id}` - order detail with items and events
- `PATCH /orders/{order_id}/status` - update status using the state machine
- `POST /orders/{order_id}/cancel` - cancel and release reservations

Customers can only view/cancel their own orders. Staff/admin roles receive broader order access.

### `FastApi/app/api/reservation.py`

Reservation endpoints:

- `POST /reservations/reserve`
- `POST /reservations/release/{order_id}`
- `GET /reservations/{order_id}`

Reservation operations use warehouse and inventory row locks and rollback on failure.

### `FastApi/app/api/allocation.py`

- `POST /allocation/{order_id}` - calculate the best warehouse allocation

## 9. Business services

### `FastApi/app/services/order_service.py`

Contains the order state machine and order creation logic.

Valid transitions:

```text
pending    -> confirmed, cancelled
confirmed  -> processing, cancelled
processing -> shipped, cancelled
shipped    -> delivered, cancelled
delivered  -> no transitions
cancelled  -> no transitions
```

Order creation:

1. Checks `idempotency_key`
2. Verifies that the warehouse belongs to the tenant
3. Requires at least one item
4. Validates all products
5. Uses product unit prices
6. Creates the order and order items
7. Adds an `order_placed` event
8. Commits the transaction

When status becomes `confirmed`, the service calls the reservation service. When status becomes `cancelled`, it restores active reserved quantities.

### `FastApi/app/services/reservation_service.py`

`reserve_order_stock()` reserves all order items from one warehouse.

The process:

1. Locks the order row
2. Requires a pending order
3. Rejects duplicate active reservations
4. Combines duplicate product quantities
5. Sorts and locks inventory rows
6. Checks available quantity for every product
7. Decreases `available_quantity`
8. Increases `reserved_quantity`
9. Creates reservation records
10. Assigns the warehouse to the order
11. Commits atomically

Any failure rolls the entire transaction back.

### `FastApi/app/services/allocation_service.py`

Calculates allocation for pending or confirmed orders.

**Strategy 1: Greedy single warehouse**

For each active tenant warehouse, the service counts how many required products it can fully supply. It succeeds when one warehouse can supply every product.

**Strategy 2: Fallback split**

If no single warehouse can fulfill everything:

- It assigns each product to the warehouse with the most available stock
- It uses only a partial quantity when needed
- It marks unavailable products as unfulfilled
- It reports partial or full allocation

The response includes strategy, warehouses used, per-product allocation, unallocated product IDs, and a human-readable message.

## 10. Database migrations

### `FastApi/alembic.ini`

Configures Alembic's migration location as `FastApi/migrations`.

### `FastApi/migrations/env.py`

- Loads database settings
- Imports SQLAlchemy metadata
- Supports online and offline migrations
- Uses `app.models` to discover all table definitions

### Migration files

- `950ed920054f_initial_tables.py`
- `538203abe058_initial_tables.py`
- `ee110864fb67_make_user_tenant_id_nullable.py`

These migration revisions create initial tables and later permit users to have a nullable tenant ID.

## 11. Frontend entry point

### `Angular/src/main.ts`

Bootstraps the Angular standalone application with `appConfig`.

### `Angular/src/app/app.ts`

Defines the root application component.

### `Angular/src/app/app.config.ts`

Provides:

- Browser error listeners
- Angular router
- HttpClient
- The authentication interceptor

### `Angular/src/app/app.routes.ts`

Public routes:

- `/` - landing page
- `/login`
- `/register/admin`
- `/register/customer`

Protected `/dashboard` routes:

- `/dashboard/admin-home`
- `/dashboard/customer-home`
- `/dashboard/warehouse-home`
- `/dashboard/inventory-home`
- `/dashboard/fulfillment-home`
- `/dashboard/warehouses` - placeholder
- `/dashboard/products` - placeholder
- `/dashboard/staff`
- `/dashboard/inventory`
- `/dashboard/orders`
- `/dashboard/fulfillment`
- `/dashboard/allocation`

Unknown routes redirect to the landing page.

## 12. Frontend authentication

### `Angular/src/app/services/auth.service.ts`

Stores the login response in `localStorage`:

- `token`
- `user`

Role-based dashboard redirects:

- Admin -> `/dashboard/admin-home`
- Warehouse Manager -> `/dashboard/warehouse-home`
- Inventory Staff -> `/dashboard/inventory-home`
- Order Fulfillment Staff -> `/dashboard/fulfillment-home`
- Customer -> `/dashboard/customer-home`

It also provides helpers for logout, role checks, current user, token, and login state.

### `Angular/src/app/interceptors/auth.interceptor.ts`

Adds `Authorization: Bearer <token>` to every HTTP request when a token exists.

### `Angular/src/app/guards/auth.guard.ts`

Protects `/dashboard`. Redirects unauthenticated users to `/login`.

## 13. Frontend dashboard and pages

### `pages/dashboard/dashboard.ts`

Main logged-in layout.

- Reads name and roles from `AuthService`
- Builds a role-filtered sidebar
- Sets role-specific home route
- Exposes logout

### Page components

- `landing`: Project entry page
- `login`: User login form
- `register-admin`: Admin registration
- `register-customer`: Customer registration
- `admin-home`: Admin dashboard
- `customer-home`: Customer dashboard
- `warehouse-home`: Warehouse manager dashboard
- `inventory-home`: Inventory staff dashboard
- `fulfillment-home`: Fulfillment staff dashboard
- `staff`: Staff management UI
- `placeholder`: Placeholder for warehouses and products routes
- `home`: Additional home component

Some pages are currently simple placeholders or static UI; only inventory, orders, and allocation include substantial backend integration.

## 14. Frontend feature components

### Inventory feature

`features/inventory/inventory.ts`

Provides:

- Inventory list
- Summary for product count, available quantity, and reserved quantity
- Add stock form
- Edit available quantity
- Delete inventory row
- Loading and backend error messages

Uses `core/services/inventory.ts`.

### Orders feature

`features/orders/orders.ts`

Provides:

- Order list
- Place-order form with multiple items
- Priority and warehouse ID
- Idempotency key based on timestamp
- Order detail and event history
- Reserve-stock action
- Cancel-order action
- Status CSS class helper

Uses `core/services/order.service.ts`.

### Allocation feature

`features/allocation/allocation.ts`

Accepts an order ID and displays:

- Strategy used
- Full/partial allocation status
- Warehouse count
- Per-product allocation
- Allocated/required quantities
- Unallocated products

Uses `core/services/allocation.service.ts`.

### Fulfillment feature

`features/fulfillment/fulfillment.ts`

Is currently a minimal empty component and does not yet implement fulfillment operations.

### Dashboard feature

`features/dashboard/dashboard.ts`

Appears to be an additional dashboard component but is not currently the main protected layout routed from `app.routes.ts`.

## 15. Frontend HTTP services

### `core/services/inventory.ts`

Calls:

- `GET /inventory/`
- `GET /inventory/warehouse/{warehouseId}`
- `POST /inventory/`
- `PUT /inventory/{inventoryId}`
- `DELETE /inventory/{inventoryId}`

### `core/services/order.service.ts`

Calls:

- `POST /orders/`
- `GET /orders/`
- `GET /orders/{orderId}`
- `POST /orders/{orderId}/cancel`
- `POST /reservations/reserve`

### `core/services/allocation.service.ts`

Calls:

- `POST /allocation/{orderId}`

## 16. Angular testing files

Tests exist beside major components:

- `app.spec.ts`
- `dashboard.spec.ts`
- `fulfillment.spec.ts`
- `inventory.spec.ts`
- `orders.spec.ts`
- `main-layout.spec.ts`
- `inventory.spec.ts` under core services

The test setup uses Angular TestBed and Vitest/jsdom dependencies. Many files may be generated starter tests and should be reviewed for coverage rather than assumed to test full backend behavior.

## 17. Important configuration files

### `Angular/package.json`

Defines:

- `npm start` / `ng serve`
- `npm run build`
- `npm run watch`
- `npm test`
- Angular dependencies
- Vitest/TypeScript developer dependencies

### `Angular/angular.json`

Angular CLI workspace/build configuration.

### `Angular/src/styles.scss` and `styles.css`

Global frontend style entry files.

### `Angular/src/index.html`

HTML shell containing `<app-root>`.

### `FastApi/.env`

Contains environment-specific database and JWT settings.

### Security warning

The current `.env` file contains credentials/secrets and is likely unsuitable to share or commit. It should be excluded, and database passwords, JWT secrets, and any hard-coded admin key should be rotated when the project is deployed. Do not paste `.env` values into ChatGPT or public documentation.

## 18. Dependency risk/maintenance notes

The backend `requirements.txt` appears incomplete for the code actually imported. The source imports packages that are not clearly listed, including:

- `sqlalchemy`
- `psycopg` or another PostgreSQL driver
- `pyjwt`
- `pwdlib`
- `alembic`

The file also appears UTF-16 encoded, while many Python package tools read UTF-8. Converting it to UTF-8 and adding the complete runtime package set would improve setup reliability.

Other notable implementation issues to discuss:

- The admin registration key is hard-coded in source
- CORS is restricted to one localhost origin
- JWT secret and database credentials are in `.env`
- The frontend currently calls a hard-coded backend URL
- User role/tenant checks rely on dynamically assigned `user.roles`
- Fulfillment UI is currently incomplete
- Warehouse and product frontend routes are placeholders
- Allocation does not reserve or change inventory; it only calculates allocation
- Reservation comment says PostgreSQL row locking, and the code uses `with_for_update()`
- The order status API automatically reserves stock on confirmation
- The allocation endpoint requires a pending or confirmed order but does not itself create reservations
- Duplicate order items are combined in reservation logic
- Several API exception handlers produce generic 500 responses

## 19. Typical request flows

### Login flow

```text
Angular Login
  -> POST /auth/login
  -> Verify password
  -> Load user roles
  -> Create JWT
  -> Save token and user in localStorage
  -> Redirect according to role
```

### Authenticated API flow

```text
Angular HttpClient
  -> Auth interceptor adds Authorization header
  -> FastAPI HTTPBearer dependency reads token
  -> JWT is decoded
  -> User and roles are loaded
  -> Role dependency authorizes endpoint
```

### Order creation flow

```text
Customer/Admin
  -> POST /orders/
  -> Validate warehouse and products
  -> Create Order and OrderItems
  -> Create order_placed event
  -> Return order
```

### Confirmation/reservation flow

```text
Staff/Admin
  -> PATCH /orders/{id}/status with "confirmed"
  -> Validate pending -> confirmed transition
  -> Lock order and inventory rows
  -> Verify quantities
  -> Move quantity from available to reserved
  -> Create Reservation records
  -> Add status event
  -> Commit
```

### Cancellation flow

```text
Customer/Admin
  -> POST /orders/{id}/cancel
  -> Validate status transition
  -> Find active reservations
  -> Return reserved quantities to available inventory
  -> Mark reservations released
  -> Mark order cancelled
```

### Allocation flow

```text
Admin/Warehouse Manager
  -> POST /allocation/{orderId}
  -> Load order items
  -> Load active tenant warehouses
  -> Load available inventory
  -> Try one warehouse for the full order
  -> Otherwise split products across warehouses
  -> Return allocation report
```

## 20. Recommended project commands

### Backend

```bash
cd FastApi
python -m pip install -r requirements.txt
python seed_roles.py
uvicorn app.main:app --reload
```

API documentation should normally be available at:

- Swagger UI: `http://localhost:8000/docs`
- OpenAPI JSON: `http://localhost:8000/openapi.json`

### Frontend

```bash
cd Angular
npm install
npm start
```

The frontend should open at `http://localhost:4200`.

### Tests/build

```bash
cd Angular
npm test
npm run build
```

## 21. Suggested ChatGPT prompt

You can paste this file into ChatGPT and then ask:

> "Using this project summary, explain the complete system to me. Start with architecture and then explain the backend models, authentication, order state machine, reservation logic, allocation algorithm, Angular routes, components, and data flow. Ask me at the end of each section whether I want code-level examples. Use simple language but include important technical terms."
