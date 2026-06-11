from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import asc, desc

from database import get_db
from models import Restaurant, User
from schemas import (
    RestaurantCreate,
    RestaurantUpdate,
    RestaurantResponse,
    PaginatedRestaurants
)
from auth import get_current_user

router = APIRouter()

# Columns that are allowed for sorting — prevents SQL injection via sort param
SORTABLE_COLUMNS = {
    "restaurant_name": Restaurant.restaurant_name,
    "cuisine_type": Restaurant.cuisine_type,
    "city": Restaurant.city,
    "id": Restaurant.id,
}


@router.post(
    "",
    response_model=RestaurantResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new restaurant"
)
def create_restaurant(
    restaurant_data: RestaurantCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)   # 🔒 requires valid JWT
):
    """
    Creates a new restaurant. Requires JWT token in Authorization header.
    Automatically links the restaurant to the logged-in user via created_by.
    """

    # Check if restaurant email already exists
    existing = db.query(Restaurant).filter(Restaurant.email == restaurant_data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A restaurant with this email already exists."
        )

    new_restaurant = Restaurant(
        restaurant_name=restaurant_data.restaurant_name.strip(),
        cuisine_type=restaurant_data.cuisine_type.strip(),
        phone_number=restaurant_data.phone_number,
        email=restaurant_data.email,
        address=restaurant_data.address.strip(),
        city=restaurant_data.city.strip(),
        state=restaurant_data.state.strip(),
        zip_code=restaurant_data.zip_code,
        created_by=current_user.id       # link to the logged-in user
    )

    db.add(new_restaurant)
    db.commit()
    db.refresh(new_restaurant)

    return new_restaurant


@router.get(
    "",
    response_model=PaginatedRestaurants,
    summary="Get all restaurants with pagination and sorting"
)
def get_all_restaurants(
    page: int = Query(default=1, ge=1, description="Page number starting from 1"),
    size: int = Query(default=10, ge=1, le=100, description="Number of results per page"),
    sort: str = Query(default="id", description="Column to sort by: restaurant_name, cuisine_type, city, id"),
    order: str = Query(default="asc", description="Sort order: asc or desc"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)   # 🔒 requires valid JWT
):
    """
    Returns all restaurants with pagination.
    Example: GET /api/restaurants?page=1&size=10&sort=restaurant_name&order=asc
    """

    # Validate sort column (only allow known columns)
    sort_column = SORTABLE_COLUMNS.get(sort, Restaurant.id)

    # Apply sort direction
    sort_expr = asc(sort_column) if order.lower() != "desc" else desc(sort_column)

    # Count total records (for the client to know total pages)
    total = db.query(Restaurant).count()

    # Fetch the correct page: offset skips the previous pages, limit caps the count
    restaurants = (
        db.query(Restaurant)
        .order_by(sort_expr)
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )

    return {
        "total": total,
        "page": page,
        "size": size,
        "restaurants": restaurants
    }


@router.get(
    "/{restaurant_id}",
    response_model=RestaurantResponse,
    summary="Get a single restaurant by ID"
)
def get_restaurant_by_id(
    restaurant_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)   # 🔒 requires valid JWT
):
    """
    Returns a single restaurant by its ID.
    Returns 404 if no restaurant with that ID exists.
    """
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()

    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Restaurant with ID {restaurant_id} not found."
        )

    return restaurant


@router.put(
    "/{restaurant_id}",
    response_model=RestaurantResponse,
    summary="Update a restaurant"
)
def update_restaurant(
    restaurant_id: int,
    update_data: RestaurantUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)   # 🔒 requires valid JWT
):
    """
    Updates a restaurant by ID. Only the fields you send will be updated.
    You can send just one field (e.g. only city) and the rest stay unchanged.
    """

    # Find the restaurant
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()

    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Restaurant with ID {restaurant_id} not found."
        )

    # If email is being changed, check it's not already used by another restaurant
    if update_data.email and update_data.email != restaurant.email:
        existing = db.query(Restaurant).filter(
            Restaurant.email == update_data.email,
            Restaurant.id != restaurant_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Another restaurant with this email already exists."
            )

    # Update only the fields that were provided (exclude_unset=True skips None fields)
    update_fields = update_data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(restaurant, field, value)

    db.commit()
    db.refresh(restaurant)

    return restaurant


@router.delete(
    "/{restaurant_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a restaurant"
)
def delete_restaurant(
    restaurant_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)   # 🔒 requires valid JWT
):
    """
    Deletes a restaurant by ID.
    Returns 404 if the restaurant doesn't exist.
    """
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()

    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Restaurant with ID {restaurant_id} not found."
        )

    db.delete(restaurant)
    db.commit()

    return {"message": f"Restaurant '{restaurant.restaurant_name}' deleted successfully."}
