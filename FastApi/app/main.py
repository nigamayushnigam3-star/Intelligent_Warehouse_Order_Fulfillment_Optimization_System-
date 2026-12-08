from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from fastapi.openapi.utils import get_openapi
from app.api.health import router as health_router
from app.api.auth import router as auth_router
from app.api.auth import admin_router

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
    allow_origins=["http://localhost:4200"],  # Angular dev server
    allow_credentials=True,
    allow_methods=["*"],   # GET, POST, PUT, DELETE sab allowed
    allow_headers=["*"],   # Authorization header bhi allowed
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


@app.get("/health")
def root():
    return {
        "message": "Welcome to Warehouse Backend",
        "status": "running"
    }
