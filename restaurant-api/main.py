from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from dotenv import load_dotenv

load_dotenv()

# Import database engine and Base to auto-create tables on startup
from database import engine, Base
import models  # noqa: F401 — must be imported so SQLAlchemy registers the table definitions

# Import routers
from routers import users, restaurants

# ─────────────────────────────────────────────
# Create tables in the database if they don't exist yet
# (In production you'd use Alembic migrations instead)
# ─────────────────────────────────────────────
Base.metadata.create_all(bind=engine)

# ─────────────────────────────────────────────
# Create the FastAPI app
# ─────────────────────────────────────────────
app = FastAPI(
    title="Restaurant Management API",
    description="A secure REST API to manage restaurants with JWT authentication.",
    version="1.0.0",
)


# ─────────────────────────────────────────────
# Custom error handler for validation errors (400)
# Without this, Pydantic errors return a confusing nested JSON.
# This makes them clean and readable.
# ─────────────────────────────────────────────
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        field = " → ".join(str(loc) for loc in error["loc"] if loc != "body")
        errors.append({"field": field, "message": error["msg"]})
    return JSONResponse(
        status_code=400,
        content={"detail": "Validation failed", "errors": errors}
    )


# ─────────────────────────────────────────────
# Register routers (attach your route groups to the app)
# ─────────────────────────────────────────────
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(restaurants.router, prefix="/api/restaurants", tags=["Restaurants"])


# ─────────────────────────────────────────────
# Root endpoint — just a health check
# ─────────────────────────────────────────────
@app.get("/", tags=["Health"])
def root():
    return {"status": "running", "message": "Restaurant Management API is live 🍽️"}
