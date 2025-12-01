from fastapi import APIRouter , UploadFile, Depends
from typing import List
from fastapi.responses import ORJSONResponse
from fastapi.exceptions import HTTPException
from app.controllers.v1.repair_controller import extract_invoice_controller
from app.utils.header_util import header_util

repair_router = APIRouter()

@repair_router.post("/repair/invoice")
async def extract_invoice(
    images : List[UploadFile],
    auth : str = Depends(header_util)
):
    
    try:
        response = await extract_invoice_controller(images)
    except Exception as e:
        # print(e)
        status_code = getattr(e, 'status_code', 500)
        message = getattr(e, 'message', "UNEXPECTED SERVER ERROR")
        raise HTTPException(detail=message, status_code=status_code)

    return ORJSONResponse(content={"data" : response},
                          status_code=200)