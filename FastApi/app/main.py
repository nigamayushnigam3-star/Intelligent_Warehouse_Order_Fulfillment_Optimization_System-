from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from fastapi.openapi.utils import get_openapi
from app.api.health import router as health_router
from app.api.auth import router as auth_router
from app.api.auth import admin_router
from app.api.reservation import router as reservation_router
from app.api.warehouse import router as warehouse_router
from app.api.product import router as product_router
from app.api.inventory import router as inventory_router
from app.api.order import router as order_router
from app.api.allocation import router as allocation_router
from app.api.queue import router as queue_router
from app.api.route import router as route_router
from app.api.websocket import router as websocket_router
from app.api.payment import router as payment_router

app = FastAPI(
    title="Intelligent Warehouse and Order Fulfillment Optimization System"
)

# -----------------------------------------------
# CORS MIDDLEWARE
# Angular (localhost:4200) ko browser se backend
# call karne ki permission deta hai.
# Bina iske browser request block kar deta.
# -----------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"], 
) 


# Attach Bearer security scheme so the Swagger Authorize button works
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    schema = get_openapi(
        title=app.title,
        version="1.0.0",
        routes=app.routes,
    )

    schema.setdefault("components", {}).setdefault("securitySchemes", {})["BearerAuth"] = {
        "type": "http",
        "scheme": "bearer",
        "bearerFormat": "JWT",
    }

    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi


# Health Router
app.include_router(
    health_router,
    prefix="/api",
    tags=["Health"]
)

# Authentication Router
app.include_router(auth_router)
app.include_router(admin_router)

# Reservation Router
app.include_router(reservation_router)

# Warehouse Router
app.include_router(warehouse_router)

# Product Router
app.include_router(product_router)

# Inventory Router
app.include_router(inventory_router)

# Order Router
app.include_router(order_router)

# Allocation Router
app.include_router(allocation_router)

# Queue Router
app.include_router(queue_router)

# Route / Dijkstra Router
app.include_router(route_router)

# WebSocket Router
app.include_router(websocket_router)

# Payment Router
app.include_router(payment_router)


@app.get("/health")
def root():
    return {
        "message": "Welcome to Warehouse Backend",
        "status": "running"
    } 