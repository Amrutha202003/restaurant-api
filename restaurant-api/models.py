from sqlalchemy import Column, String, BigInteger, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    """
    This class represents the 'users' table in the database.
    Each attribute = one column in the table.
    """
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone_number = Column(String(20), nullable=False)
    password = Column(String(255), nullable=False)  # stored as bcrypt hash, never plain text

    # This line links each user to their restaurants (one user can own many restaurants)
    restaurants = relationship("Restaurant", back_populates="owner")


class Restaurant(Base):
    """
    This class represents the 'restaurants' table in the database.
    """
    __tablename__ = "restaurants"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    restaurant_name = Column(String(255), nullable=False)
    cuisine_type = Column(String(100), nullable=False)
    phone_number = Column(String(20), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    address = Column(String(500), nullable=False)
    city = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    zip_code = Column(String(20), nullable=False)

    # Foreign key: links to the user who created this restaurant
    created_by = Column(BigInteger, ForeignKey("users.id"), nullable=False)

    # This line lets us do restaurant.owner to get the User object
    owner = relationship("User", back_populates="restaurants")
