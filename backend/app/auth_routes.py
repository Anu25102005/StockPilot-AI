from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field

from backend.app.database import supabase, supabase_auth
from backend.app.auth import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


@router.post("/register")
def register(data: RegisterRequest):
    try:
        response = supabase_auth.auth.sign_up({
            "email": str(data.email),
            "password": data.password
        })

        user = response.user

        if user is None:
            raise HTTPException(
                status_code=400,
                detail="Registration failed."
            )

        supabase.table("user_roles").upsert({
            "user_id": str(user.id),
            "role": "staff"
        }).execute()

        if response.session is None:
            return {
                "message": "Registration successful. Check your email to confirm your account before logging in.",
                "email_confirmation_required": True
            }

        return {
            "message": "Registration successful.",
            "access_token": response.session.access_token,
            "token_type": "bearer",
            "user": {
                "id": str(user.id),
                "email": user.email,
                "role": "staff"
            }
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Registration failed. Check the email, password, and Supabase configuration."
        )


@router.post("/login")
def login(data: LoginRequest):
    try:
        response = supabase_auth.auth.sign_in_with_password({
            "email": str(data.email),
            "password": data.password
        })

        if response.user is None or response.session is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password."
            )

        user_id = str(response.user.id)

        role_response = (
            supabase.table("user_roles")
            .select("role")
            .eq("user_id", user_id)
            .execute()
        )

        if not role_response.data:
            raise HTTPException(
                status_code=403,
                detail="User role is not configured."
            )

        return {
            "message": "Login successful.",
            "access_token": response.session.access_token,
            "token_type": "bearer",
            "user": {
                "id": user_id,
                "email": response.user.email,
                "role": role_response.data[0]["role"]
            }
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Login failed. Check your email and password, and confirm your email if required."
        )


@router.get("/me")
def get_profile(current_user: dict = Depends(get_current_user)):
    return {
        "user": current_user
    }
