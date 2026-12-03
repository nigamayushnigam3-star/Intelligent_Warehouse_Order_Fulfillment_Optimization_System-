from fastapi import FastAPI 
from app.api.health import router as health_router 

app = FastAPI(
    title = "Intelligent Warehouse and Order Fulfillment Optimization System "
) 

app.include_router(
    health_router,
    prefix="/api",
    tags=["Health"] 

)

@app.get("/health")
def root():
    return{
        "message": "Welcome to Warehouse Backend",
        "status": "running"
    }
 