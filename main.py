from fastapi import FastAPI, Depends, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException as FastAPIHTTPException
from pydantic import BaseModel

from supabase_client import supabase
from auth import get_current_user


app = FastAPI(
    title="Auth API",
    version="1.0",
    description="Supabase-backed authentication with public and protected routes.",
)


@app.exception_handler(FastAPIHTTPException)
async def custom_http_exception_handler(request: Request, exc: FastAPIHTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


class AuthCredentials(BaseModel):
    email: str = ""
    password: str = ""

@app.post("/auth/signup", status_code=201, summary="Create a new account")
async def signup(payload: AuthCredentials):
    if not payload.email or not payload.password:
        return JSONResponse(status_code=400, content={"error": "email and password are required"})
    try:
        result = supabase.auth.sign_up({"email": payload.email, "password": payload.password})
    except Exception as e:
        return JSONResponse(status_code=400, content={"error": str(e)})
    return JSONResponse(status_code=201, content={"user": result.user.model_dump(mode="json")})

@app.post("/auth/login", summary="Authenticate and receive tokens")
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

@app.get("/public/info", summary="Public, unauthenticated data")
async def public_info():
    return {"message": "Welcome stranger! This info is public."}


@app.get("/protected/profile", summary="Get the current user's profile")
async def get_profile(auth=Depends(get_current_user)):
    user, _token = auth
    return {
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }

@app.get("/protected/dashboard", summary="Second protected route (demonstrates reuse)")
async def get_dashboard(auth=Depends(get_current_user)):
    user, _token = auth
    return {"message": f"Welcome to your dashboard, {user.email}."}

@app.post("/auth/logout", status_code=204, summary="Invalidate the current session")
async def logout(auth=Depends(get_current_user)):
    _user, token = auth
    try:
        supabase.auth.sign_out(token)
    except Exception:
        pass  # sign_out failing server-side shouldn't block the client from discarding its token
    return JSONResponse(status_code=204, content=None)