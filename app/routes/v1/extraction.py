import json
from fastapi import APIRouter , UploadFile , Depends , Form, HTTPException
from fastapi.responses import ORJSONResponse,FileResponse
from app.controllers.v1 import extraction_controller
from app.models.email.email import * 
from typing import List , Annotated,Literal
from app.utils.header_util import header_util


extraction_router = APIRouter()

@extraction_router.post("/chassis")
async def get_chasis(chassis : UploadFile,
                     auth : str= Depends(header_util)):
    
    data = await extraction_controller.get_chassi_controller(chassis)

    return ORJSONResponse(content={"data" : data},status_code=200)

@extraction_router.post("/multiple")
async def get_multiple_image_data(image1 : UploadFile,
                                  image2 : UploadFile,
                                  auth : str = Depends(header_util)):
    
    data = await extraction_controller.get_data_multiple_images([image1,image2])

    return ORJSONResponse(content={"data" : data},status_code=200)

@extraction_router.post("/email")
async def get_email_data(email : EmailData,
                         auth : str = Depends(header_util)):
    # print(email)
    data = await extraction_controller.get_email_data(email)

    return ORJSONResponse(content={"data" : data},status_code=200)


@extraction_router.post("/voice")
async def get_voice_data(voice : UploadFile, vehicle_type: str = Form(""), auth : str = Depends(header_util)):        
    data = await extraction_controller.get_voice_data(voice, vehicle_type)
    return ORJSONResponse(content={"data" : data},status_code=200)

@extraction_router.post("/lor")
async def get_lor_data(
    doc_type : Annotated[Literal[
        "registration_certificate",
        "pan_card",
        "aadhaar_card",
        "driving_license",
        "policy_document",
        "claim_form",
        "estimate_bill",
        "prior_policy_document",
        "pis_report",
        "odometer_image",
        "cancelled_cheque"
    ], Form(...)],
    images : List[UploadFile],
    auth : str = Depends(header_util)
):
    try:
        data = await extraction_controller.get_doc_data(images,doc_type)
        
        if isinstance(data, str):
            parsed_data = json.loads(data)
        else:
            parsed_data = data
            
        return ORJSONResponse(content={"data": parsed_data}, status_code=200)
    except Exception as e:
        print(f"Error while processing the request: {e}")
        return ORJSONResponse(content={"error": str(e)}, status_code=500)

@extraction_router.post("/annotate",response_class=FileResponse)
async def annotate_image(image : UploadFile,
                        auth : str = Depends(header_util)):
    
    img_path = await extraction_controller.get_annotated_image(image)
    return FileResponse(img_path,media_type="image/jpeg")


@extraction_router.post("/damage/serialize")
async def partdata_serializer(parts_data : str = Form(...),
                              vehicle_type: str = Form(default=""),
                              auth : str = Depends(header_util)):
    data = await extraction_controller.partdata_serializer_controller(parts_data, vehicle_type)
    return ORJSONResponse(content={"data" : data},
                        status_code=200)


@extraction_router.post("/validate/document/type")
async def validate_the_doc_type(
    images : List[UploadFile],
    auth : str = Depends(header_util)
):
    
    file_names = []
    for img in images:
        file_names.append(img.filename)

    data = await extraction_controller.verify_doc_type(images=images, file_names=file_names)
    return ORJSONResponse(content={"data" : json.loads(data)},status_code=200)


@extraction_router.post("/vehicle/number")
async def vehicle_number(
    images: list[UploadFile],
    auth: str = Depends(header_util)
):
    data = await extraction_controller.get_vehicle_number_details(images=images)
    return ORJSONResponse(content={"data": json.loads(data)}, status_code=200)


@extraction_router.post("/engine/number")
async def engine_number(
    images: list[UploadFile],
    auth: str = Depends(header_util)
):
    data = await extraction_controller.get_engine_number_details(images=images)
    return ORJSONResponse(content={"data": json.loads(data)}, status_code=200)


@extraction_router.post("/city/tier")
async def city_tier(
    city: str = Form(...),
    auth: str = Depends(header_util)
):
    return await extraction_controller.fetch_city_tier(city=city)
    # return ORJSONResponse(content={"data": json.loads(data)}, status_code=200)


@extraction_router.post("/vehicle/type", status_code=200, response_class=ORJSONResponse)
async def vehicle_type(
    maker_name: str = Form(...),
    model_name: str = Form(...),
    auth: str = Depends(header_util)
):
    return await extraction_controller.fetch_vehicle_type(
        maker_name=maker_name, model_name=model_name
    )


@extraction_router.post("/email/data", status_code=200, response_class=ORJSONResponse)
async def email_data(
    subject: str = Form(default=""),
    body: str = Form(default=""),
    flag: str = Form(default=""),
    quoted_text: str = Form(default=""),
    auth: str = Depends(header_util)
):
    try:
        return await extraction_controller.fetch_email_data(
            subject=subject, body=body, flag=flag, quoted_text=quoted_text
        )
    except Exception as e:
        # print(e)
        raise HTTPException(status_code=500, detail=f"Something went wrong in email data route {e}")
    

@extraction_router.post("/claim/settled")
async def get_claim_settled_data(images : list[UploadFile], auth : str= Depends(header_util)):
    
    data = await extraction_controller.get_email_attachments_data(images)
    if isinstance(data, str):
        data = json.loads(data)  
    return ORJSONResponse(content={"data" : data},status_code=200)


@extraction_router.post("/generate/claim")
async def get_claim_details(
    image: UploadFile,
    auth: str= Depends(header_util)
):
    
    data = await extraction_controller.get_claim_details_image(image=image)

    return ORJSONResponse(content={"data" : data},status_code=200)

@extraction_router.post("/generate/claim/text")
async def get_claim_details_text(
    text: str = Form(...),
    auth: str= Depends(header_util)
):

    data = await extraction_controller.get_claim_details_from_text(text=text)
    return ORJSONResponse(content={"data" : data},status_code=200)

@extraction_router.post("/fetch/ro/test")
async def get_claim_details(
    auth: str= Depends(header_util)
):
    
    data = await extraction_controller.fetch_ro_data()
    return ORJSONResponse(content={"data" : data},status_code=200)

@extraction_router.post("/transcribe/voice")
async def get_voice_transcription(voice : UploadFile, auth : str = Depends(header_util)):        
    data = await extraction_controller.get_voice_transcription(voice)
    return ORJSONResponse(content={"data" : data},status_code=200)

@extraction_router.post("/accident/cause/professional")
async def post_cause_professional( cause_text: str = Form(""), auth : str = Depends(header_util)):        
    data = await extraction_controller.get_professional_cause(cause_text)
    return ORJSONResponse(content={"data" : data},status_code=200)
