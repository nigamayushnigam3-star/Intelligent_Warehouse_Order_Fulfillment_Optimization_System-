# =============================================
# PRODUCT CRUD API
# =============================================
# Endpoints:
#   POST   /products/       → Create product
#   GET    /products/       → List all products (tenant-scoped)
#   GET    /products/{id}   → Get single product
#   PUT    /products/{id}   → Update product
#   DELETE /products/{id}   → Delete product
#
# Auth: JWT required
# Tenant-scoped: har user apne tenant ka data dekhega
# =============================================

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.product import Product
from app.models.user import User
from app.schemas.product import (
    ProductCreateRequest,
    ProductUpdateRequest,
    ProductResponse
)
from app.api.dependencies import get_current_user, require_roles

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


# -------------------------------------------------
# CREATE PRODUCT
# POST /products/
# Admin only
# -------------------------------------------------
@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED
)
def create_product(
    data: ProductCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin"))
):
    if current_user.tenant_id is None:
        raise HTTPException(
            status_code=400,
            detail="Admin is not associated with any organization"
        )

    # SKU unique honi chahiye per tenant
    existing = db.query(Product).filter(
        Product.tenant_id == current_user.tenant_id,
        Product.sku == data.sku
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Product with SKU '{data.sku}' already exists"
        )

    product = Product(
        tenant_id=current_user.tenant_id,
        sku=data.sku,
        product_name=data.product_name,
        description=data.description,
        unit_price=data.unit_price
    )

    db.add(product)
    db.commit()
    db.refresh(product)
    return product


# -------------------------------------------------
# LIST ALL PRODUCTS
# GET /products/
# Admin, Warehouse Manager, Inventory Staff
# -------------------------------------------------
@router.get(
    "/",
    response_model=list[ProductResponse]
)
def list_products(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager", "Inventory Staff")
    )
):
    products = db.query(Product).filter(
        Product.tenant_id == current_user.tenant_id
    ).all()

    return products


# -------------------------------------------------
# GET SINGLE PRODUCT
# GET /products/{product_id}
# -------------------------------------------------
@router.get(
    "/{product_id}",
    response_model=ProductResponse
)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager", "Inventory Staff")
    )
):
    product = db.query(Product).filter(
        Product.product_id == product_id,
        Product.tenant_id == current_user.tenant_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product


# -------------------------------------------------
# UPDATE PRODUCT
# PUT /products/{product_id}
# Admin only
# -------------------------------------------------
@router.put(
    "/{product_id}",
    response_model=ProductResponse
)
def update_product(
    product_id: int,
    data: ProductUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin"))
):
    product = db.query(Product).filter(
        Product.product_id == product_id,
        Product.tenant_id == current_user.tenant_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    # Sirf jo fields bheje hain wahi update karo
    if data.product_name is not None:
        product.product_name = data.product_name
    if data.description is not None:
        product.description = data.description
    if data.unit_price is not None:
        product.unit_price = data.unit_price

    db.commit()
    db.refresh(product)
    return product


# -------------------------------------------------
# DELETE PRODUCT
# DELETE /products/{product_id}
# Admin only
# -------------------------------------------------
@router.delete(
    "/{product_id}",
    status_code=status.HTTP_200_OK
)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin"))
):
    product = db.query(Product).filter(
        Product.product_id == product_id,
        Product.tenant_id == current_user.tenant_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    db.delete(product)
    db.commit()

    return {"message": f"Product '{product.product_name}' deleted successfully"}
