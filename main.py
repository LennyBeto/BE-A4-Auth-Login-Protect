from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from supabase_client import supabase
from auth import get_current_user


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Server running and connected to Supabase")
    yield


app = FastAPI(
    title="Auth API",
    version="1.0",
    description="Supabase-backed authentication with public and protected routes.",
    lifespan=lifespan,
)


class AuthCredentials(BaseModel):
    email: str = ""
    password: str = ""


@app.post("/auth/signup", status_code=201)
async def signup(payload: AuthCredentials):
    if not payload.email or not payload.password:
        return JSONResponse(status_code=400, content={"error": "email and password are required"})
    try:
        result = supabase.auth.sign_up({"email": payload.email, "password": payload.password})
    except Exception as e:
        return JSONResponse(status_code=400, content={"error": str(e)})
    return JSONResponse(status_code=201, content={"user": result.user.model_dump(mode="json")})

@app.post("/auth/login")
async def login(payload: AuthCredentials):
    if not payload.email or not payload.password:
        return JSONResponse(status_code=400, content={"error": "email and password are required"})

    try:
        result = supabase.auth.sign_in_with_password(
            {"email": payload.email, "password": payload.password}
        )
    except Exception:
        return JSONResponse(status_code=401, content={"error": "Invalid login credentials"})

    return {
        "access_token": result.session.access_token,
        "refresh_token": result.session.refresh_token,
    }

@app.get("/public/info")
async def public_info():
    return {"message": "Welcome stranger! This info is public."}


@app.get("/protected/profile")
async def get_profile(request: Request):
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer ") or not auth_header[7:].strip():
        return JSONResponse(status_code=401, content={"error": "Access token required"})

    token = auth_header[7:].strip()

    try:
        result = supabase.auth.get_user(token)
    except Exception:
        return JSONResponse(status_code=401, content={"error": "Invalid or expired token"})

    if result is None or result.user is None:
        return JSONResponse(status_code=401, content={"error": "Invalid or expired token"})

    user = result.user
    return {
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


@app.get("/protected/dashboard")
async def get_dashboard(auth=Depends(get_current_user)):
    user, _token = auth
    return {"message": f"Welcome to your dashboard, {user.email}."}


@app.post("/auth/logout", status_code=204)
async def logout(auth=Depends(get_current_user)):
    _user, token = auth
    try:
        supabase.auth.sign_out(token)
    except Exception:
        pass
    return JSONResponse(status_code=204, content=None)