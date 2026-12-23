
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from backend.app.database import supabase

security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please log in."
        )

    access_token = credentials.credentials

    # Verify Supabase access token
    try:
        response = supabase.auth.get_user(access_token)
        user = response.user

        if user is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired access token."
            )

    except HTTPException:
        raise

    except Exception as e:
        print("SUPABASE TOKEN VERIFICATION ERROR:", repr(e))
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token."
        )

    # Retrieve user role
    try:
        role_response = (
            supabase.table("user_roles")
            .select("role")
            .eq("user_id", str(user.id))
            .execute()
        )

        if not role_response.data:
            raise HTTPException(
                status_code=403,
                detail="User role is not configured."
            )

        role = role_response.data[0]["role"]

    except HTTPException:
        raise

    except Exception as e:
        print("USER ROLE VERIFICATION ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail="Unable to verify user permissions."
        )

    return {
        "id": str(user.id),
        "email": user.email,
        "role": role
    }


def require_admin(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required."
        )

    return current_user
