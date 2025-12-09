from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Simple Test API")

# -------------------------------
# In-memory fake database
# -------------------------------
users_db = {
    "1": {"id": "1", "name": "Alice", "email": "alice@example.com", "age": 25},
    "2": {"id": "2", "name": "Bob", "email": "bob@example.com", "age": 30},
}

# -------------------------------
# Request Models
# -------------------------------
class CreateUser(BaseModel):
    name: str
    email: str
    age: Optional[int] = None


class LoginRequest(BaseModel):
    email: str
    password: str


# -------------------------------
# Endpoints
# -------------------------------

@app.get("/users")
def get_users(page: int = 1, limit: int = 10, x_request_id: Optional[str] = Header(None)):
    return {
        "requestId": x_request_id,
        "page": page,
        "limit": limit,
        "users": list(users_db.values())
    }


@app.get("/users/{userId}")
def get_user_details(userId: str):
    if userId not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    return users_db[userId]


@app.post("/users", status_code=201)
def create_user(
    user: CreateUser,
    x_admin_token: str = Header(...)
):
    # Simulate conflict
    for u in users_db.values():
        if u["email"] == user.email:
            raise HTTPException(status_code=409, detail="Email already exists")

    new_id = str(len(users_db) + 1)
    users_db[new_id] = {"id": new_id, **user.dict()}
    return {"message": "User created successfully", "user": users_db[new_id]}


@app.post("/login")
def login(request: LoginRequest):
    # Fake authentication
    if request.email != "test@example.com" or request.password != "password123":
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return {"message": "Login successful", "token": "sample-jwt-token"}
