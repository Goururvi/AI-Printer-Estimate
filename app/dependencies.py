from fastapi import Header, HTTPException
from app.config import get_settings

settings = get_settings()


def verify_api_key(x_api_key: str = Header(...)):
    """Verify API key from request header."""
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key
