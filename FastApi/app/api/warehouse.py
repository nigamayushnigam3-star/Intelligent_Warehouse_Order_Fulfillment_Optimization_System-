from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.warehouse import Warehouse
from app.models.user import User
from app.schemas.warehouse import (
    WarehouseCreateRequest,
    WarehouseUpdateRequest,
    WarehouseResponse
)
from app.api.dependencies import get_current_user, require_roles
from app.services.location_service import create_warehouse_location

router = APIRouter(
    prefix="/warehouses",
    tags=["Warehouses"]
)

@router.post(
    "/",
    response_model=WarehouseResponse,
    status_code=status.HTTP_201_CREATED
)
def create_warehouse(
    data: WarehouseCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin"))
):
    # Admin ka tenant_id hona chahiye
    if current_user.tenant_id is None:
        raise HTTPException(
            status_code=400,
            detail="Admin is not associated with any organization"
        )

    # Same naam ka warehouse already hai kya?
    existing = db.query(Warehouse).filter(
        Warehouse.tenant_id == current_user.tenant_id,
        Warehouse.warehouse_name == data.warehouse_name
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Warehouse with this name already exists"
        )

    warehouse = Warehouse(
        tenant_id=current_user.tenant_id,
        warehouse_name=data.warehouse_name,
        address=data.address,
        status="active"
    )

    db.add(warehouse)
    db.flush()   # warehouse_id generate karo

    # Auto-create a route location for this warehouse
    create_warehouse_location(db, warehouse)

    db.commit()
    db.refresh(warehouse)
    return warehouse

@router.get(
    "/",
    response_model=list[WarehouseResponse]
)
def list_warehouses(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Warehouse Manager"))
):
    warehouses = db.query(Warehouse).filter(
        Warehouse.tenant_id == current_user.tenant_id
    ).all()

    return warehouses

@router.get(
    "/{warehouse_id}",
    response_model=WarehouseResponse
)
def get_warehouse(
    warehouse_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin", "Warehouse Manager"))
):
    warehouse = db.query(Warehouse).filter(
        Warehouse.warehouse_id == warehouse_id,
        Warehouse.tenant_id == current_user.tenant_id
    ).first()

    if not warehouse:
        raise HTTPException(
            status_code=404,
            detail="Warehouse not found"
        )

    return warehouse

@router.put(
    "/{warehouse_id}",
    response_model=WarehouseResponse
)
def update_warehouse(
    warehouse_id: int,
    data: WarehouseUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin"))
):
    warehouse = db.query(Warehouse).filter(
        Warehouse.warehouse_id == warehouse_id,
        Warehouse.tenant_id == current_user.tenant_id
    ).first()

    if not warehouse:
        raise HTTPException(
            status_code=404,
            detail="Warehouse not found"
        )

    # Sirf jo fields bheje hain wahi update karo
    if data.warehouse_name is not None:
        warehouse.warehouse_name = data.warehouse_name
    if data.address is not None:
        warehouse.address = data.address
    if data.status is not None:
        warehouse.status = data.status

    db.commit()
    db.refresh(warehouse)
    return warehouse

@router.delete(
    "/{warehouse_id}",
    status_code=status.HTTP_200_OK
)
def delete_warehouse(
    warehouse_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin"))
):
    warehouse = db.query(Warehouse).filter(
        Warehouse.warehouse_id == warehouse_id,
        Warehouse.tenant_id == current_user.tenant_id
    ).first()

    if not warehouse:
        raise HTTPException(
            status_code=404,
            detail="Warehouse not found"
        )

    db.delete(warehouse)
    db.commit()

    return {"message": f"Warehouse '{warehouse.warehouse_name}' deleted successfully"}
