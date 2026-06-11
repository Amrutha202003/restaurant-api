# Restaurant Management API

A secure REST API built with **Python FastAPI** and **PostgreSQL**.

---

## Prerequisites

Make sure you have installed:
- Python 3.11 or higher → https://www.python.org/downloads/
- PostgreSQL 15 or higher → https://www.postgresql.org/download/
- Postman (for testing) → https://www.postman.com/downloads/

---

## Step-by-Step Setup

### 1. Clone / download the project
```bash
cd restaurant-api
```

### 2. Create a virtual environment
```bash
python -m venv venv

# Activate it:
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac / Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create the PostgreSQL database
Open pgAdmin or the psql command line and run:
```sql
CREATE DATABASE restaurant_db;
```

### 5. Configure environment variables
Open the `.env` file and update:
```
DATABASE_URL=postgresql://postgres:YourActualPassword@localhost/restaurant_db
SECRET_KEY=any-long-random-string-you-choose
```

### 6. Start the server
```bash
uvicorn main:app --reload
```

The API will start at: **http://localhost:8000**

---

## Testing the API

### Option A: Swagger UI (recommended for demo)
Open your browser: **http://localhost:8000/docs**

You'll see all endpoints with a live "Try it out" button.

### Option B: Postman
Import the `postman_collection.json` file included in this project.

---

## API Endpoints

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| POST | /api/users/register | No | Register new user |
| POST | /api/users/login | No | Login and get JWT token |
| POST | /api/restaurants | Yes | Create restaurant |
| GET | /api/restaurants | Yes | Get all (paginated) |
| GET | /api/restaurants/{id} | Yes | Get by ID |
| PUT | /api/restaurants/{id} | Yes | Update restaurant |
| DELETE | /api/restaurants/{id} | Yes | Delete restaurant |

### Using the JWT token
After login, copy the `access_token` value.

In Postman: **Authorization tab → Bearer Token → paste token**

In Swagger UI: Click **Authorize** (top right) → paste the token.

---

## Demo credentials (from seed data)
```
Email:    aamiya@example.com
Password: password123
```

---

## Project Structure
```
restaurant-api/
├── main.py           # App entry point, registers all routes
├── database.py       # Database connection setup
├── models.py         # Database table definitions
├── schemas.py        # Request/response validation shapes
├── auth.py           # Password hashing + JWT token logic
├── routers/
│   ├── users.py      # Register + Login endpoints
│   └── restaurants.py# All restaurant CRUD endpoints
├── seed.sql          # Sample data SQL script
├── requirements.txt  # Python dependencies
└── .env              # Environment config (DB password, secret key)
```
