# =============================================
# ALLOCATION SCHEMAS
# =============================================

from pydantic import BaseModel, Field
from typing import Optional


# -------------------------------------------------
# REQUEST — Kaunse order ko allocate karna hai
# -------------------------------------------------
class AllocationRequest(BaseModel):
    order_id: int = Field(gt=0)


# -------------------------------------------------
# Single product allocation detail
# Kaunsa product, kahan se, kitna
# -------------------------------------------------
class ProductAllocationDetail(BaseModel):
    product_id:        int
    product_name:      str
    required_quantity: int
    allocated_quantity: int
    warehouse_id:      int
    warehouse_name:    str
    fulfilled:         bool   # pura mila ya nahi


# -------------------------------------------------
# RESPONSE — Full allocation result
# -------------------------------------------------
class AllocationResponse(BaseModel):
    order_id:            int
    strategy_used:       str   # "greedy_single" / "fallback_split"
    fully_allocated:     bool  # sab products mile?
    warehouses_used:     int   # kitne warehouses use hue
    allocations:         list[ProductAllocationDetail]
    unallocated_products: list[int]   # jo nahi mile product_ids
    message:             str
