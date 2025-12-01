from fastapi import APIRouter
from fastapi.responses import JSONResponse

healthcheck_router = APIRouter()

@healthcheck_router.get("/")
async def healthcheck():
    return  JSONResponse(content={"data" : "live"},
                         status_code=200)