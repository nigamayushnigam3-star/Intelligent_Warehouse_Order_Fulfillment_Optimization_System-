# =============================================
# INVENTORY CRUD API
# =============================================
# Endpoints:
#   POST   /inventory/              → Add stock (create/update inventory row)
#   GET    /inventory/              → List all inventory (tenant-scoped)
#   GET    /inventory/{id}          → Get single inventory row
#   GET    /inventory/warehouse/{id}→ Get all stock in one warehouse
#   PUT    /inventory/{id}          → Update stock quantity
#   DELETE /inventory/{id}          → Remove inventory row
#
# Auth: JWT required
# Note: Inventory is linked to warehouse + product
#       Ek warehouse mein ek product ka ek hi row hoga
# =============================================

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.inventory import Inventory
from app.models.warehouse import Warehouse
from app.models.product import Product
from app.models.user import User
from app.schemas.inventory import (
    InventoryAddRequest,
    InventoryUpdateRequest,
    InventoryResponse,
    InventoryDetailResponse
)
from app.api.dependencies import get_current_user, require_roles

router = APIRouter(
    prefix="/inventory",
    tags=["Inventory"]
)


# -------------------------------------------------
# ADD STOCK
# POST /inventory/
# Warehouse mein product ka stock add karo.
# Agar row already hai to quantity badhao,
# nahi hai to naya row banao. 
# Admin / Warehouse Manager / Inventory Staff
# -------------------------------------------------
@router.post(
    "/",
    response_model=InventoryResponse,
    status_code=status.HTTP_201_CREATED
)
def add_stock(
    data: InventoryAddRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager", "Inventory Staff")
    )
):
    # Warehouse exist karta hai aur same tenant ka hai?
    warehouse = db.query(Warehouse).filter(
        Warehouse.warehouse_id == data.warehouse_id,
        Warehouse.tenant_id == current_user.tenant_id
    ).first()

    if not warehouse:
        raise HTTPException(
            status_code=404,
            detail="Warehouse not found or not in your organization"
        )

    # Product exist karta hai aur same tenant ka hai?
    product = db.query(Product).filter(
        Product.product_id == data.product_id,
        Product.tenant_id == current_user.tenant_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found or not in your organization"
        )

    # Inventory row already hai kya?
    inventory = db.query(Inventory).filter(
        Inventory.warehouse_id == data.warehouse_id,
        Inventory.product_id == data.product_id
    ).first()

    if inventory:
        # Row hai — quantity badhao
        inventory.available_quantity += data.quantity
    else:
        # Row nahi hai — naya banao
        inventory = Inventory(
            warehouse_id=data.warehouse_id,
            product_id=data.product_id,
            available_quantity=data.quantity,
            reserved_quantity=0
        )
        db.add(inventory)

    db.commit()
    db.refresh(inventory)
    return inventory


# -------------------------------------------------
# LIST ALL INVENTORY
# GET /inventory/
# Poore tenant ka inventory
# -------------------------------------------------
@router.get(
    "/",
    response_model=list[InventoryDetailResponse]
)
def list_inventory(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager", "Inventory Staff")
    )
):
    # Join inventory with warehouse and product
    rows = (
        db.query(
            Inventory,
            Warehouse.warehouse_name,
            Product.product_name,
            Product.sku
        )
        .join(Warehouse, Warehouse.warehouse_id == Inventory.warehouse_id)
        .join(Product, Product.product_id == Inventory.product_id)
        .filter(Warehouse.tenant_id == current_user.tenant_id)
        .all()
    )

    result = []
    for inv, warehouse_name, product_name, sku in rows:
        result.append(InventoryDetailResponse(
            inventory_id=inv.inventory_id,
            warehouse_id=inv.warehouse_id,
            warehouse_name=warehouse_name,
            product_id=inv.product_id,
            product_name=product_name,
            sku=sku,
            available_quantity=inv.available_quantity,
            reserved_quantity=inv.reserved_quantity,
            updated_at=inv.updated_at
        ))

    return result


# -------------------------------------------------
# GET INVENTORY BY WAREHOUSE
# GET /inventory/warehouse/{warehouse_id}
# Ek specific warehouse ka saara stock
# -------------------------------------------------
@router.get(
    "/warehouse/{warehouse_id}",
    response_model=list[InventoryDetailResponse]
)
def get_warehouse_inventory(
    warehouse_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager", "Inventory Staff")
    )
):
    # Warehouse is tenant ka hai?
    warehouse = db.query(Warehouse).filter(
        Warehouse.warehouse_id == warehouse_id,
        Warehouse.tenant_id == current_user.tenant_id
    ).first()

    if not warehouse:
        raise HTTPException(
            status_code=404,
            detail="Warehouse not found"
        )

    rows = (
        db.query(
            Inventory,
            Warehouse.warehouse_name,
            Product.product_name,
            Product.sku
        )
        .join(Warehouse, Warehouse.warehouse_id == Inventory.warehouse_id)
        .join(Product, Product.product_id == Inventory.product_id)
        .filter(Inventory.warehouse_id == warehouse_id)
        .all()
    )

    result = []
    for inv, warehouse_name, product_name, sku in rows:
        result.append(InventoryDetailResponse(
            inventory_id=inv.inventory_id,
            warehouse_id=inv.warehouse_id,
            warehouse_name=warehouse_name,
            product_id=inv.product_id,
            product_name=product_name,
            sku=sku,
            available_quantity=inv.available_quantity,
            reserved_quantity=inv.reserved_quantity,
            updated_at=inv.updated_at
        ))

    return result


# -------------------------------------------------
# GET SINGLE INVENTORY ROW
# GET /inventory/{inventory_id}
# -------------------------------------------------
@router.get(
    "/{inventory_id}",
    response_model=InventoryResponse
)
def get_inventory(
    inventory_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager", "Inventory Staff")
    )
):
    inventory = (
        db.query(Inventory)
        .join(Warehouse, Warehouse.warehouse_id == Inventory.warehouse_id)
        .filter(
            Inventory.inventory_id == inventory_id,
            Warehouse.tenant_id == current_user.tenant_id
        )
        .first()
    )

    if not inventory:
        raise HTTPException(
            status_code=404,
            detail="Inventory record not found"
        )

    return inventory


# -------------------------------------------------
# UPDATE STOCK QUANTITY
# PUT /inventory/{inventory_id}
# Stock quantity directly set karo
# -------------------------------------------------
@router.put(
    "/{inventory_id}",
    response_model=InventoryResponse
)
def update_stock(
    inventory_id: int,
    data: InventoryUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager", "Inventory Staff")
    )
):
    inventory = (
        db.query(Inventory)
        .join(Warehouse, Warehouse.warehouse_id == Inventory.warehouse_id)
        .filter(
            Inventory.inventory_id == inventory_id,
            Warehouse.tenant_id == current_user.tenant_id
        )
        .first()
    )

    if not inventory:
        raise HTTPException(
            status_code=404,
            detail="Inventory record not found"
        )

    # Reserved se kam nahi ho sakta available quantity
    if data.available_quantity < inventory.reserved_quantity:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Available quantity cannot be less than "
                f"reserved quantity ({inventory.reserved_quantity})"
            )
        )

    inventory.available_quantity = data.available_quantity

    db.commit()
    db.refresh(inventory)
    return inventory


# -------------------------------------------------
# DELETE INVENTORY ROW
# DELETE /inventory/{inventory_id}
# Admin only
# -------------------------------------------------
@router.delete(
    "/{inventory_id}",
    status_code=status.HTTP_200_OK
)
def delete_inventory(
    inventory_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin"))
):
    inventory = (
        db.query(Inventory)
        .join(Warehouse, Warehouse.warehouse_id == Inventory.warehouse_id)
        .filter(
            Inventory.inventory_id == inventory_id,
            Warehouse.tenant_id == current_user.tenant_id
        )
        .first()
    )

    if not inventory:
        raise HTTPException(
            status_code=404,
            detail="Inventory record not found"
        )

    # Reserved stock hai to delete mat karo
    if inventory.reserved_quantity > 0:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete inventory with active reservations"
        )

    db.delete(inventory)
    db.commit()

    return {"message": "Inventory record deleted successfully"}
