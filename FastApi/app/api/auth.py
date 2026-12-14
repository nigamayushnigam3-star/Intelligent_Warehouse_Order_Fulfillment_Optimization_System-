from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db

from app.models.user import User
from app.models.role import Role
from app.models.user_role import UserRole
from app.models.tenant import Tenant

from app.schemas.authentication import (
    AdminRegisterRequest,
    CustomerRegisterRequest,
    StaffRegisterRequest,
    LoginRequest,
    LoginResponse,
    UserResponse
) 


from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)

from app.api.dependencies import get_current_user, require_roles 


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)
admin_router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
) 


# COMMON REGISTRATION FUNCTION
def create_user(
    name: str,
    email: str,
    password: str,
    role_name: str,
    db: Session,
    organization_name: str = None
):
    existing_user = db.query(User).filter(User.email == email).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    role = db.query(Role).filter(
        Role.role_name == role_name
    ).first()

    if role is None:
        raise HTTPException(
            status_code=500,
            detail=f"{role_name} role not found. Please seed roles first."
        )

    try:
        tenant_id = None

        # Create Tenant only for Admin
        if role_name == "Admin":
            tenant = Tenant(
                name=organization_name,
                status="active"
            )

            db.add(tenant)
            db.flush()

            tenant_id = tenant.tenant_id

        new_user = User(
            tenant_id=tenant_id,
            name=name,
            email=email,
            password_hash=hash_password(password),
            is_active=True
        )

        db.add(new_user)
        db.flush()

        user_role = UserRole(
            user_id=new_user.user_id,
            role_id=role.role_id
        )

        db.add(user_role)
        db.commit()
        db.refresh(new_user)

        return UserResponse(
            user_id=new_user.user_id,
            name=new_user.name,
            email=new_user.email,
            tenant_id=new_user.tenant_id,
            roles=[role_name]
        )

    except Exception:
        db.rollback()
        raise


# 1. ADMIN REGISTRATION API
@router.post(
    "/register/admin",
    response_model=UserResponse,
    status_code=201
)
def register_admin(
    user_data: AdminRegisterRequest,
    db: Session = Depends(get_db)
):
    # Admin key verify karo — sirf sahi key wala register kar sakta hai
    ADMIN_SECRET_KEY = "726892"
    if user_data.admin_key != ADMIN_SECRET_KEY:
        raise HTTPException(
            status_code=403,
            detail="Invalid admin key. You are not authorized to register as Admin."
        )

    return create_user(
        name=user_data.name,
        email=user_data.email,
        password=user_data.password,
        role_name="Admin",
        organization_name=user_data.organization_name,
        db=db
    )
<<<<<<< Updated upstream

=======
>>>>>>> Stashed changes

# 2. CUSTOMER REGISTRATION API
@router.post(
    "/register/customer",
    response_model=UserResponse,
    status_code=201
)
def register_customer(
    user_data: CustomerRegisterRequest,
    db: Session = Depends(get_db)
):
    return create_user(
        name=user_data.name,
        email=user_data.email,
        password=user_data.password,
        role_name="Customer",
        db=db
    )


# 3. LOGIN API
@router.post("/login", response_model=LoginResponse)
def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == login_data.email
    ).first()

    if user is None or not verify_password(
        login_data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Your account is inactive"
        )

    roles = (
        db.query(Role.role_name)
        .join(UserRole, UserRole.role_id == Role.role_id)
        .filter(UserRole.user_id == user.user_id)
        .all()
    )

    role_names = [role[0] for role in roles]

    access_token = create_access_token({
        "sub": str(user.user_id),
        "tenant_id": user.tenant_id,
        "roles": role_names
    })

    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        user_id=user.user_id,
        name=user.name,
        email=user.email,
        roles=role_names
    )


# 4. GET LOGGED-IN USER API
@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user)
):
    return UserResponse(
        user_id=current_user.user_id,
        name=current_user.name,
        email=current_user.email,
        tenant_id=current_user.tenant_id,
        roles=current_user.roles
    )

# ADMIN CREATE STAFF API

@admin_router.post(
    "/create-staff",
    response_model=UserResponse,
    status_code=201
)
def create_staff(
    staff_data: StaffRegisterRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("Admin"))
):

    # Check Admin organization
    if current_user.tenant_id is None:
        raise HTTPException(
            status_code=400,
            detail="Admin is not associated with any organization"
        )

    # Check existing email
    existing_user = db.query(User).filter(
        User.email == staff_data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    # Find role
    role = db.query(Role).filter(
        Role.role_name == staff_data.role_name
    ).first()

    if role is None:
        raise HTTPException(
            status_code=404,
            detail="Requested role not found"
        )

    try:

        # Create staff account
        new_staff = User(
            tenant_id=current_user.tenant_id,
            name=staff_data.name,
            email=staff_data.email,
            password_hash=hash_password(staff_data.password),
            is_active=True
        )

        db.add(new_staff)
        db.flush()

        # Assign role
        user_role = UserRole(
            user_id=new_staff.user_id,
            role_id=role.role_id
        )

        db.add(user_role)

        # Save in database
        db.commit()
        db.refresh(new_staff)

        return UserResponse(
            user_id=new_staff.user_id,
            name=new_staff.name,
            email=new_staff.email,
            tenant_id=new_staff.tenant_id,
            roles=[staff_data.role_name]
        )

    except Exception:
        db.rollback()
        raise

