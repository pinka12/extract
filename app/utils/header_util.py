from fastapi import Header
from fastapi.exceptions import HTTPException
from app.Config import ENV_PROJECT

def header_util(auth: str = Header(...)):
    if auth is None:
        raise HTTPException(
            status_code=403,
            detail="secret key header is missing"
        )
    
    if auth != ENV_PROJECT.SECRET_KEY:
        raise HTTPException(
            status_code=403,
            detail="wrong secret key"
        )