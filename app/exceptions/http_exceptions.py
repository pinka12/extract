from fastapi.exceptions import HTTPException

INVALID_IMAGE_EXTENSION = HTTPException(
    status_code=400,
    detail="WRONG IMAGE EXTENSION"
)

INVALID_VOICE_EXTENSION = HTTPException(
    status_code=400,
    detail="FILE EXTENSION NOT SUPPORTED"
)