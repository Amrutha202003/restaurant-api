from pydantic import BaseModel, EmailStr, field_validator
import re


# ─────────────────────────────────────────────
# USER SCHEMAS
# ─────────────────────────────────────────────

class UserRegister(BaseModel):
    """
    This is the shape of data we expect when someone registers.
    Pydantic will automatically reject requests missing any of these fields.
    """
    first_name: str
    last_name: str
    email: EmailStr          # EmailStr validates email format automatically
    phone_number: str
    password: str

    @field_validator("first_name", "last_name")
    @classmethod
    def name_must_not_be_empty(cls, v):
        v = v.strip()
        if not v:
            raise ValueError("Name fields cannot be blank")
        return v

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v):
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        return v

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v):
        # Strips spaces/dashes then checks: digits only, 7–15 chars
        cleaned = re.sub(r"[\s\-\(\)\+]", "", v)
        if not cleaned.isdigit():
            raise ValueError("Phone number must contain only digits, spaces, dashes, or + sign")
        if not (7 <= len(cleaned) <= 15):
            raise ValueError("Phone number must be between 7 and 15 digits")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """
    What we send BACK to the client — notice password is NOT included.
    Never return the hashed password in a response.
    """
    id: int
    first_name: str
    last_name: str
    email: str
    phone_number: str

    class Config:
        from_attributes = True   # allows converting SQLAlchemy model → this schema


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


# ─────────────────────────────────────────────
# RESTAURANT SCHEMAS
# ─────────────────────────────────────────────

class RestaurantCreate(BaseModel):
    restaurant_name: str
    cuisine_type: str
    phone_number: str
    email: EmailStr
    address: str
    city: str
    state: str
    zip_code: str

    @field_validator("restaurant_name", "cuisine_type", "address", "city", "state")
    @classmethod
    def must_not_be_empty(cls, v):
        v = v.strip()
        if not v:
            raise ValueError("This field cannot be blank")
        return v

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v):
        cleaned = re.sub(r"[\s\-\(\)\+]", "", v)
        if not cleaned.isdigit():
            raise ValueError("Phone number must contain only digits")
        if not (7 <= len(cleaned) <= 15):
            raise ValueError("Phone number must be between 7 and 15 digits")
        return v

    @field_validator("zip_code")
    @classmethod
    def validate_zip(cls, v):
        # Accepts formats: 560001 (India) or 12345 or 12345-6789 (US)
        v = v.strip()
        if not re.match(r"^\d{4,10}(-\d{4})?$", v):
            raise ValueError("Invalid zip code format. Use digits only, e.g. 560001")
        return v


class RestaurantUpdate(BaseModel):
    """
    All fields optional for update — client can send only the fields they want to change.
    """
    restaurant_name: str | None = None
    cuisine_type: str | None = None
    phone_number: str | None = None
    email: EmailStr | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    zip_code: str | None = None

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v):
        if v is None:
            return v
        cleaned = re.sub(r"[\s\-\(\)\+]", "", v)
        if not cleaned.isdigit():
            raise ValueError("Phone number must contain only digits")
        if not (7 <= len(cleaned) <= 15):
            raise ValueError("Phone number must be between 7 and 15 digits")
        return v

    @field_validator("zip_code")
    @classmethod
    def validate_zip(cls, v):
        if v is None:
            return v
        v = v.strip()
        if not re.match(r"^\d{4,10}(-\d{4})?$", v):
            raise ValueError("Invalid zip code format")
        return v


class RestaurantResponse(BaseModel):
    id: int
    restaurant_name: str
    cuisine_type: str
    phone_number: str
    email: str
    address: str
    city: str
    state: str
    zip_code: str
    created_by: int

    class Config:
        from_attributes = True


class PaginatedRestaurants(BaseModel):
    total: int
    page: int
    size: int
    restaurants: list[RestaurantResponse]
