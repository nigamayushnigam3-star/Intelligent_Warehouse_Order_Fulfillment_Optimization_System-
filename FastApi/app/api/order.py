# =============================================
# ORDER API ROUTER
# =============================================
# Endpoints:
#   POST   /orders/                    → Create order (idempotency protected)
#   GET    /orders/                    → List my orders
#   GET    /orders/{order_id}          → Get order detail (items + events)
#   PATCH  /orders/{order_id}/status   → Update status (state machine)
#   POST   /orders/{order_id}/cancel   → Cancel order + release stock
# =============================================

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.order_event import OrderEvent
from app.models.user import User
from app.schemas.order import (
    OrderCreateRequest,
    OrderStatusUpdateRequest,
    OrderResponse,
    OrderDetailResponse,
    OrderItemResponse,
    OrderEventResponse
)
from app.services.order_service import create_order, update_order_status
from app.api.dependencies import get_current_user, require_roles

router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


# -------------------------------------------------
# CREATE ORDER
# POST /orders/
# Customer order place karta hai.
# Idempotency key duplicate orders rokti hai.
# Auth: Customer / Admin
# -------------------------------------------------
@router.post(
    "/",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
def place_order(
    data: OrderCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Customer", "Admin")
    )
):
    try:
        order = create_order(
            db=db,
            user_id=current_user.user_id,
            tenant_id=current_user.tenant_id,
            warehouse_id=data.warehouse_id,
            idempotency_key=data.idempotency_key,
            items=[
                {"product_id": item.product_id, "quantity": item.quantity}
                for item in data.items
            ],
            priority=data.priority or 0
        )
        return order

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to place order. Please try again."
        )


# -------------------------------------------------
# LIST MY ORDERS
# GET /orders/
# Customer apne orders dekhta hai.
# Admin / WM sab orders dekh sakte hain.
# -------------------------------------------------
@router.get(
    "/",
    response_model=list[OrderResponse]
)
def list_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    roles = current_user.roles

    # Admin / Warehouse Manager / Fulfillment Staff → sab orders
    if any(r in roles for r in ["Admin", "Warehouse Manager", "Order Fulfillment Staff"]):
        orders = db.query(Order).order_by(
            Order.priority.desc(),
            Order.created_at.asc()
        ).all()
    else:
        # Customer → sirf apne orders
        orders = db.query(Order).filter(
            Order.user_id == current_user.user_id
        ).order_by(Order.created_at.desc()).all()

    return orders


# -------------------------------------------------
# GET ORDER DETAIL
# GET /orders/{order_id}
# Items + event history ke saath
# -------------------------------------------------
@router.get(
    "/{order_id}",
    response_model=OrderDetailResponse
)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.order_id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    # Customer sirf apna order dekh sakta hai
    roles = current_user.roles
    if "Customer" in roles and order.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own orders"
        )

    # Items fetch karo
    items = db.query(OrderItem).filter(
        OrderItem.order_id == order_id
    ).all()

    # Events fetch karo (audit trail)
    events = db.query(OrderEvent).filter(
        OrderEvent.order_id == order_id
    ).order_by(OrderEvent.created_at.asc()).all()

    return OrderDetailResponse(
        order_id=order.order_id,
        user_id=order.user_id,
        warehouse_id=order.warehouse_id,
        status=order.status,
        priority=order.priority,
        idempotency_key=order.idempotency_key,
        created_at=order.created_at,
        updated_at=order.updated_at,
        items=[
            OrderItemResponse(
                order_item_id=i.order_item_id,
                product_id=i.product_id,
                quantity=i.quantity,
                unit_price=i.unit_price
            ) for i in items
        ],
        events=[
            OrderEventResponse(
                event_id=e.event_id,
                event_type=e.event_type,
                description=e.description,
                created_at=e.created_at
            ) for e in events
        ]
    )


# -------------------------------------------------
# UPDATE ORDER STATUS
# PATCH /orders/{order_id}/status
# State machine validate karega — invalid transitions block hongi
# Auth: Admin / Warehouse Manager / Fulfillment Staff
# -------------------------------------------------
@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse
)
def change_order_status(
    order_id: int,
    data: OrderStatusUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("Admin", "Warehouse Manager", "Order Fulfillment Staff")
    )
):
    try:
        order = update_order_status(
            db=db,
            order_id=order_id,
            new_status=data.status,
            tenant_id=current_user.tenant_id
        )
        return order

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update order status."
        )


# -------------------------------------------------
# CANCEL ORDER
# POST /orders/{order_id}/cancel
# Order cancel karo + reservation automatically release hogi
# Auth: Customer (apna order) / Admin
# -------------------------------------------------
@router.post(
    "/{order_id}/cancel",
    response_model=OrderResponse
)
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.order_id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )

    # Customer sirf apna order cancel kar sakta hai
    roles = current_user.roles
    if "Customer" in roles and order.user_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only cancel your own orders"
        )

    try:
        order = update_order_status(
            db=db,
            order_id=order_id,
            new_status="cancelled",
            tenant_id=current_user.tenant_id
        )
        return order

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to cancel order."
        )
