from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from jose import jwt
from datetime import datetime, timedelta

app = FastAPI()

SECRET_KEY = "gsan_secret_key"
ALGORITHM = "HS256"

# ------------------ MOCK DB ------------------
users = {
    "admin": {
        "password": "1234",
        "user_id": "1"
    }
}

allowed_devices = set()

# ------------------ MODELS ------------------
class LoginRequest(BaseModel):
    username: str
    password: str
    device_id: str

class DeviceRequest(BaseModel):
    device_id: str

# ------------------ AUTH ------------------
@app.post("/login")
def login(data: LoginRequest):

    if data.device_id not in allowed_devices:
        raise HTTPException(status_code=403, detail="Device not allowed")

    user = users.get(data.username)

    if not user or user["password"] != data.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = jwt.encode(
        {
            "sub": user["user_id"],
            "exp": datetime.utcnow() + timedelta(days=1)
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return {
        "token": token,
        "user_id": user["user_id"]
    }

# ------------------ DEVICE REGISTRATION ------------------
@app.post("/device/register")
def register_device(data: DeviceRequest):
    allowed_devices.add(data.device_id)
    return {"status": "device registered"}

# ------------------ TEST ROUTE ------------------
@app.get("/")
def root():
    return {"status": "GSAN Backend Running"}
