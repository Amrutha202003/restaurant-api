from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import User
from schemas import UserRegister, UserLogin, UserResponse, TokenResponse
from auth import hash_password, verify_password, create_access_token
import bcrypt

# APIRouter groups all user-related routes together
router = APIRouter()


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user"
)
def register_user(user_data: UserRegister, db: Session = Depends(get_db)):
    """
    Registers a new user.
    - Checks if email is already taken (returns 409 if yes)
    - Hashes the password with bcrypt before saving
    - Returns the new user (without password)
    """

    # Step 1: Check if this email is already registered
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists."
        )

    # Step 2: Hash the password — NEVER save plain text
    hashed_pw = hash_password(user_data.password)

    # Step 3: Create the User object and save to database
    new_user = User(
        first_name=user_data.first_name.strip(),
        last_name=user_data.last_name.strip(),
        email=user_data.email,
        phone_number=user_data.phone_number,
        password=hashed_pw
    )

    db.add(new_user)
    db.commit()           # saves to database
    db.refresh(new_user)  # reloads the saved object (so we get the auto-generated id)

    return new_user


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login and get a JWT token"
)
def login_user(credentials: UserLogin, db: Session = Depends(get_db)):
    # Strip whitespace and lowercase the email before querying
    email_clean = credentials.email.strip().lower()
    
    user = db.query(User).filter(User.email == email_clean).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Debug: print to terminal so we can see what's happening
    print(f"DEBUG — stored hash: {repr(user.password)}")
    print(f"DEBUG — plain password: {repr(credentials.password)}")
    
    match = bcrypt.checkpw(
        credentials.password.encode("utf-8"),
        user.password.strip().encode("utf-8")
    )
    print(f"DEBUG — match result: {match}")

    if not match:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": access_token, "token_type": "bearer"}