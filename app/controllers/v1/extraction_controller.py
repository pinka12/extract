import asyncio
import aiofiles
import os
import json
from uuid import uuid4
from app.modules.gpt.gpts import gpt
from app.modules.async_req.async_req import areq
from fastapi import UploadFile
from app.exceptions.http_exceptions import *
from app.utils.image_writer import image_writer_normal
from app.utils.audio_converter import convert_to_wav_format
from typing import List
from app.modules.roboflow_annotation import detector
from app.utils.enums import (
    data_dict , 
    parts_dict, 
    allowed_car_parts, 
    allowed_damage_types,
    vehicle_category_wise_parts_data,
    policy_type_dict,
)
from app.utils.validate_lor_data import validate_data
from app.models.lor_models import ClaimDataCreate
from app.Config import ENV_PROJECT
import app.models.response_models as response_models


async def get_chassi_controller(chasis : UploadFile):
    extension = chasis.filename.split('.')[-1].lower()
    allowed_extensions = {"jpg",'png','jpeg'}
    if extension not in allowed_extensions:
        raise INVALID_IMAGE_EXTENSION

    file_path = await image_writer_normal(chasis)
    
    prompt = """get the chassis number of the car from image , only return the chassis number else NULL , if the image is blurry and not visible return field blur as true else false
                if image is not relevant to chassis number then also send blur as true"""
    

    data = await gpt.send_image(image_path=file_path,prompt=prompt)

    os.remove(file_path)

    return data

async def get_data_multiple_images(images : list[UploadFile]):
    
    writer_tasks = [image_writer_normal(image) for image in images]

    image_paths = await asyncio.gather(*writer_tasks)

    prompt = "Get the all possible data from the images , only return the data in json"

    data = await gpt.send_images(image_paths,prompt)

    for image_path in image_paths:
        if os.path.exists(image_path):
             os.remove(image_path)

    return data

async def get_annotated_image(image : UploadFile):
    
    extension = image.filename.split('.')[-1]
    allowed_extensions = {"jpg",'png','jpeg'}
    if extension not in allowed_extensions:
        raise INVALID_IMAGE_EXTENSION
    id = str(uuid4())
    images_dir = os.path.abspath("images")
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)
    file_path = os.path.join(images_dir, f"{id}_{image.filename}")
    output_path = os.path.join(images_dir, f"{id}.jpg")
    async with aiofiles.open(file_path, 'wb') as out_file:
        while content := await image.read(1024): 
            await out_file.write(content)

    detector.process_image(file_path, output_path)
    return output_path
    # prompt = "get the chasis number of the car from image , only return the chassis number else NULL , if the image is blurry and not visible return field blur as true else false"

    # data = await gpt.send_image(image_path=file_path,prompt=prompt)

    # os.remove(file_path)
    # return file_path

async def get_email_data(email_data : str):

    prompt = """
    from the text given find the following fields name_of_the_insured, mobile_no, policy_issuing_office, policy_number, pol_period, date_of_loss, claim_no, claim_servicing_office, vehicle_particulars, place_of_loss, nature_of_loss, estimated_loss, garage_name_and_address, garage_contact_no.
    return data in form {"values":<value>,"missing_fields":["field_1","field_2"]}
    """
    data = await gpt.send_text(email_data,prompt) 

    return data


async def get_voice_data(voice : UploadFile, vehicle_type: str = ""):
    
    file_types = {"mp3", "m4a", "wav", "webm"}
    if voice.filename.split(".")[-1].lower() not in file_types:
        raise INVALID_VOICE_EXTENSION

    encoded_audio_data = await convert_to_wav_format(voice=voice, filename=voice.filename)
    
    if not vehicle_type:
        test_prompt = f"""
        Analyze the audio provided and extract the following information:
            1. The transcribed text of the audio.
            2. The cause of the accident.
            3. The damaged parts of the vehicle.
        Return the Transcribed Text as transcribed_text, Cause of accident as cause_of_accident.
        The identified vehicle type is "LMV" and these are the allowed_parts: {allowed_car_parts}.
        Strictly refer the allowed_parts list to match the damaged parts mentioned in the accident.
        The type of damage done to vehicle in class of {allowed_damage_types['four_wheeler']}.
        transcribed text should be in the language spoken
        cause of accident and damage parts should be in english
        if cause of accident is missing then give null and for damaged parts only give damaged keys
        each damage part can have only one damage class so if multiple damage class are there for a part then give major one only.
        Strictly follow the example resonse below to return response.
                    {{
                        "transcribed_text": "I was driving and a tree fell on my car",
                        "cause_of_accident": "A branch from a tree fell on the car",
                        "damaged_parts": {{
                            "Front_Windshield_Glass": "Damage",
                            "Rear_Bumper": "Major_Dent"
                        }}
                    }}
        output should be in JSON format only
        only return the json do not return extra text or formatting
        if you cant transcribe put null in value of all fields of json
        """
    else:
        test_prompt = f"""
        Please analyze the audio provided and extract the following information:
            1. The transcribed text of the audio.
            2. The cause of the accident.
            3. The damaged parts of the vehicle.
        
            return the Cause of accident as cause_of_accident. strictly use the vehicle_type "{vehicle_type}" and allowed_parts: {vehicle_category_wise_parts_data[vehicle_type]} to match the damaged parts mentioned in the accident.
            with its type of damage done to vehicle in class of {allowed_damage_types['two_wheeler']}. make sure everything is in english . if cause of accident is missing then give null and for damaged parts only give damaged keys
            each damage part can have only one damage class so if multiple damage class are there for a part then give major one only. Strictly follow the example resonse below to return response.
            
            Please provide the following data in a clean JSON format without any code blocks or extra newlines. Strictly return all fields with null value if you cant transcribe the audio

            Return the extracted data in JSON format as shown below:

            {{
                "transcribed_text": "I was driving and a tree fell on my car",
                "cause_of_accident": "A branch from a tree fell on the car",
                "damaged_parts": {{
                    "Front_Windshield_Glass": "Damage",
                    "Rear_Bumper": "Major_Dent"
                }}
            }}

            Ensure that the JSON is clean and does not include any additional formatting or code blocks.

        """


    return await gpt.voice_to_text_new(prompt=test_prompt, encoded_data=encoded_audio_data)


async def get_voice_transcription(voice : UploadFile):
    
    file_types = {"mp3", "m4a", "wav", "webm"}
    if voice.filename.split(".")[-1].lower() not in file_types:
        raise INVALID_VOICE_EXTENSION

    encoded_audio_data = await convert_to_wav_format(voice=voice, filename=voice.filename)
    
    test_prompt = f"""
        Your task is to Analyze the provided audio and return the audio in text:
            
        Return the Transcribed Text as transcribed_text and strictly do not modify the text, return as it is spoken in the audio. Do not translate or modify the language return same as the spokern language.
        If the audio does not contain anything or if you are enable to transcribe then strictly return null.
        
        Strictly return the response in below JSON format.
        {{
            "transcribed_text": "<transcribed text value in string>",
        }}
    """


    return await gpt.voice_to_text_new(prompt=test_prompt, encoded_data=encoded_audio_data)


async def get_professional_cause(cause_text : str):

    prompt = """
        Your task is to Analyze the provided text and modify it to make a professional response for the cause of the accident.
        Do not return the same text as it is, create a professional response for the provided cause of accident.
        
        - Strictly do not miss any minor details of the accident and do not remove any information regarding the same.
        - Return the cause of accident strictly in English.
        - If cause of accident is missing then return null for the same.
        
        Return the modified text in this JSON format as shown below:
        {{
            "cause_of_accident": "A branch from a tree fell on the car",
        }}
        Strictly follow the above JSON strcuture and ensure that the JSON is clean and does not include any additional formatting or code blocks.
    """
    data = await gpt.send_text(cause_text,prompt) 

    return data


async def get_doc_data(images : List[UploadFile],doc_type : str):

    extension = images[0].filename.split('.')[-1].lower()
    allowed_image_extensions = {"jpg",'png','jpeg'}
    if extension in allowed_image_extensions:
        writer_tasks = [image_writer_normal(image) for image in images]
        model = None

        image_paths = await asyncio.gather(*writer_tasks)

        if doc_type == "estimate_bill":
            # old prompt
            prompt1 = f"""This is an {doc_type} document, from the images return the following fields {",".join(data_dict[doc_type])} and the parts_data field is array of objects like {",".join(parts_dict['parts_data'])}. According to the part_name fetched Identify the part_type from these values for that part {",".join(parts_dict['part_types'])}. For Every part fetched also fetch the HSN_sac code, part_dep_perc (allowed values: {parts_dict["part_dep_perc"]}), part_gst_perc (allowed values: {parts_dict["part_gst_perc"]}), paint_dep_perc (allowed values: {parts_dict["paint_dep_perc"]}), labour_gst_perc (allowed values: {parts_dict["labour_gst_perc"]}), labour_opening, labour_repairing, labour_painting charges for every part. If you cannot find any value for these fields labour_opening, labour_repairing, labour_painting charges then strictly set default value as 0 for them. Return data in the json form {{ "values": <value>, "missing_fields": ["field_1", "field_2"] }}, if the image is blurry and not visible return "blur" as true, else false.
            make sure date value is separated by - and correct the date format to %Y-%m-%d or null,If there are multiple images with exact same keys then overwrite the values and dont return array of document data.All values and costs should be in proper float format without any commas.Calculate total cost of each part and use that same value for both part_total and part_claim_value. Make sure HSN_sac code should be a string"""

            # prompt - most efficient
            prompt = f""" You are an expert in understanding garage bills and extracting values from it. I will be providing you with images of a garage repair bill which can also be handwritten bill. Take your time to process the images. The bill is for insurance claim having user details, garage details plus most importantly a estimate bill table, having multiple rows(denoting each repaired part) and columns(denoting different part data). In case variable name is different in the image, make assumption based on meaning of the variable name. Ensure to capture all relevant data even if parts and labour details are not in a clear table format. Iterate through each row in table to extract this information precisely. If the garage bill is hand written try to fetch the values accuretly and if part names are not clear then understand it based on your knowledge about the vehicle parts names.
            
            Strictly Return the data in provided pydantic schema .Extract the value of these keys for each repaired part from the table, where the table row typically denotes a particular repaired part, then create a object/dict for that particular part and similarly repeat the process for each repaired parts. 
            Ensure the structure before returning the values, If the document is blurry or unreadable, return {{ "blur": true }}; otherwise, {{ "blur": false }}. Make sure to fetch parts and labour data completely and accurately. According to the part_name fetched Identify the `part_type`.
            
            Note:
            - For field `part_name` the table in image might have different column name like ["description", "particulars", "name"] these all names indicates the same `part_name`. Note that `part_name` should strictly and always be in English language (a-z, A-Z only). 
            - Similarly for field `part_total` the table in image might have different column name like ["unit-price", "rate", "unit-value", "part-value"], these value indicate price of single unit of each part which does not include any tax amount. Use this value for field `part_total` and do not add any additional amount like tax from your end. Remember to use same value of `part_total` for field `part_claim_value`
            - To fetch field `part_quantity` use the total quantity of each part, check values from columns having names like ["units", "quantity", "Qty"]
            - Remember the sequence of column names and use these sequence to avoid confusing the values at bottom rows incase column separation is not properly marked.
            """
            
            # prompt incase for multiple images-we will use this for 2nd image onwards
            prompt2 = f""" You are an expert in extracting values from garage estimate bill. I will provide you with a image of garage repair bill for insurance claim having an estimate bill table, which will have multiple rows(that represents each repaired parts) and columns(that represents part data). Your task is to find the values for the fields mentioned below. 
            
            Strictly Return the data in JSON format as [{{"blur": <value>, "parts_data": <value>}}], where ("parts_data" : <value>) indicates a dictionary `parts_data`. This will be array of object and each object will have fields: [{", ".join(parts_dict['parts_data'])}]. Extract the value of these keys for each repaired part from the table, where the table row typically denotes a particular repaired part, then create a object/dict for that particular part and similarly repeat the process for each repaired part.
            If the document is blurry or unreadable, return {{ "blur": true }}; otherwise, {{ "blur": false }}. Make sure to fetch parts and labour data completely and accurately.
            The table might have different coulmn name for `part_name` like ["description", "particulars", "name"], if column name is ["unit-price", "rate"] that indicates unit price of each part, which then calculates to ammount based on number of units/items. Rember the sequence of column name and use the same for each row if columns are not separated or distinguished properly. in case variable name is different in the image, make assumption based on meaning of the variable name. Ensure to capture all relevant data even if parts and labour details are not in a clear table format. Iterate through the document to extract this information precisely. 
            
            Strictly follow these value types:-
            - Carefully, retrieve the following information for every repaired part: [(`HSN_sac` code (as a string.)),(`part_dep_perc` (allowed values: {parts_dict["part_dep_perc"]})), (`part_gst_perc` (allowed values: {parts_dict["part_gst_perc"]})),( `paint_dep_perc` (allowed values: {parts_dict["paint_dep_perc"]})), (`labour_gst_perc` (allowed values: {parts_dict["labour_gst_perc"]})), `labour_opening`, `labour_repairing`, `labour_painting`]..
            - For [`part_name`, `part_type`, `part_service_type`, `HSN_sac`] the return type should strictly be <string> and for `part_quantity` it should be int,and rest all other fields should strictly return <float> number. Incase If value cannot be fetched, for string values use default value as empty string "" and for number return number [0].
            - alphanumeric character should be string
            - Ensure that all date values should be in this format (YYYY-MM-DD), if date is not fetched return null  
            - make sure to calculate the total cost for each part and use the same value for both `part_total` and `part_claim_value`.
            
           
            """
            model = response_models.EstimateBillResponse
             
        elif doc_type == "pis_report":
            prompt = f"""This is an {doc_type} document, from the images return the following fields {",".join(data_dict[doc_type])} and the parts_data field is array of objects like {",".join(parts_dict['damaged_parts'])}.categorize part damange damaged parts in accident as {allowed_car_parts} 
            with its type of damage done to vehicle in class of minor-dent, minor-scratch, moderate-broken, moderate-dent, moderate-scratch, severe-broken, severe-dent, severe-scratch .Return data in the json form {{ "values": <value>, "missing_fields": ["field_1", "field_2"] }}, if the image is blurry and not visible return "blur" as true, else false.
            make sure date value is separated by - and correct the date format to %Y-%m-%d or null,If there are multiple images with exact same keys then overwrite the values and dont return array of document data"""

        elif doc_type == "claim_form":
            prompt = f"""This is an {doc_type} document, from the images return the following fields {",".join(data_dict[doc_type])}. Strictly Return data in the json format as: {{ "values": <value>, "missing_fields": ["field_1", "field_2"] }}, if the image is blurry and not visible return "blur" as true, else false.
            Strictly return the entire `cause_of_accident` and return its value strictly in English language, no need to summarise the cause return with exact meaning as written in the image, just change the language to English. For the field `date` you will find its value at `date of loss` field mentioned in the document. For field `place` use the value of  `place of accident` from the document. For field `time` you will find its value in `time of loss/accident` and return the `time` as type string <HH:MM>, example if time of accident is 8:30 pm, then return "08:30 PM". 
            For the field `license_number` use the value of driving license from the image, For `vehicle_number` use the value of registration no from the image. Do not confuse between fields vehicle no and license no. You will find the values for fields ["estimated_loss", "workshop_address", "workshop_contact"] in workshop details section the image. Strictly make sure `workshop_contact` is of type(int) or null, Make sure date value is separated by `-` and is in the correct date format %Y-%m-%d or null, Strictly make sure `estimated_loss` value is of type(string) or null. If there are multiple images with exact same keys then overwrite the values and dont return array of document data. You will receive data on image as hand written texts so carefully go through it and extract the data very accuretly."""
        
        elif doc_type == "policy_document":
            # old prompt
            prompt1 = f"""This is an {doc_type} document, from the images return the following fields {",".join(data_dict[doc_type])}. Return data in the json form {{ "values": <value>, "missing_fields": ["field_1", "field_2"] }}, if the image is blurry and not visible return "blur" as true, else false. 
            you can find "policy_start_date" and "policy_end_date" under "period of insurance" section of document written as from "date" indicates start date and to "date" indicates end date, also use this to create "period_of_own_damage_cover". "type_of_policy" will be from one of these types {policy_type_dict} and use these names to find policy name in document, policy type will be present ideally in policy heading, also check if its a bundled policy of two or more types, in that case use "package_policy".
            Make sure to remove any space or "-" in between from fields ["chassis_number","vehicle_number","engine_number"], also make sure date value is separated by - and correct the date format to %Y-%m-%d or null,If there are multiple images with exact same keys then overwrite the values and dont return array of document data"""   
           
            # new prompt
            prompt = f"""This is an {doc_type} document, from the images return the following fields {",".join(data_dict[doc_type])}. Return data in the json form {{ "values": <value>, "missing_fields": ["field_1", "field_2"] }}, if the image is blurry and not visible return "blur" as true, else false. You will find values for field "policy_start_date" and "policy_end_date" under "period of insurance" section of document written as from "date" indicates start date and "to date" indicates end date, also use these values to create field "period_of_own_damage_cover". 
            For the value of "period_of_own_damage_cover", the dates inside this must be "dd-mm-yyyy" format (e.g., "15-04-2025 To 15-04-2027"). Rest for "policy_start_date" and "policy_end_date" date should strictly be in format %Y-%m-%d or null. Field "type_of_policy" will be from one of these types {policy_type_dict} and use these names to find policy name in document, policy type will be present ideally in policy heading, also check if its a bundled policy of two or more types, in that case use "package_policy". Try to find ("nil_depreciation", "consumable_coverage") fields in the document and if present return their value as: "Yes" and if not present anywhere strictly return by default: "No". Try to find "insured_declared_value" and return the total amount value as type(float). For fields ("imposed_excess", "compulsory_excess", "voluntary_excess") the return type is (float) and if values are not fetched return number[0]. For field `no_claim_bonus`, try to fetch if this its value is present in document, if yes then return "Yes" else "No". For "make_model" field return the complete make and model name as a string. For "type_of_body" field return the body type as a string.
            Make sure to remove any space or "-" in between from fields ["chassis_number","vehicle_number","engine_number"], also make sure date value is separated by - and correct the date format to %d-%m-%Y or null,If there are multiple images with exact same keys then overwrite the values and dont return array of document data""" 
                       
        elif doc_type == "prior_policy_document":
            prompt = f"""This is an {doc_type} document, from the images return the following fields {",".join(data_dict[doc_type])}. Return data in the json form {{ "values": <value>, "missing_fields": ["field_1", "field_2"] }}, if the image is blurry and not visible return "blur" as true, else false.
            you can find "effective_policy_period" under "period of insurance" section. Strictly return key value pair response for every field mentioned, if any field value is not found then set value as null for that fields. 
            make sure date value is separated by - and correct the date format to %Y-%m-%d or null,If there are multiple images with exact same keys then overwrite the values and dont return array of document data"""
        
        elif doc_type == "aadhaar_card":
            prompt = f"""This is an {doc_type} document, from the images return the following fields {",".join(data_dict[doc_type])}. Return data in the json form {{ "values": <value>, "missing_fields": ["field_1", "field_2"] }}, if the image is blurry and not visible return "blur" as true, else false. 
            Try to find all the required fields correctly, field `aadhaar_num` is an 12 digit number, make sure to remove all whitespace from it if present. For field `permanent_address` use the value of address present in the image, return the full address as it as mentioned. Also make sure DOB value is separated by - and is in correct the date format to %Y-%m-%d or null, If there are multiple images with exact same keys then overwrite the values and dont return array of document data"""   
        
        elif doc_type == "pan_card":
            prompt = f"""This is an {doc_type} document, from the images return the following fields {",".join(data_dict[doc_type])}. Return data in the json form {{ "values": <value>, "missing_fields": ["field_1", "field_2"] }}, if the image is blurry and not visible return "blur" as true, else false. 
            The field `pan_num` is a 10 digit number present in the document, fetch the number correctly from the image. Also make sure date value for DOB is separated by - and correct the date format to %Y-%m-%d or null,If there are multiple images with exact same keys then overwrite the values and dont return array of document data"""   
             
        elif doc_type == "driving_license":
            prompt = f"""This is an {doc_type} document, from the images return the following fields {",".join(data_dict[doc_type])}. Return data in the json form {{ "values": <value>, "missing_fields": ["field_1", "field_2"] }}, if the image is blurry and not visible return "blur" as true, else false. 
            For field `address` fetch the complete address from the document. Fetch the value of `vehicle_license` as it is as present in document. For field `vehicle_type` return all the vehicle types the user is premitted to drive in string, eg: "MCWG, 2WN". For the field `issuing_authority` the value may also be present as `licensing_authority` in the document. Also make sure all date value is separated by - and correct the date format to %Y-%m-%d or null,If there are multiple images with exact same keys then overwrite the values and dont return array of document data"""   
             
        elif doc_type == "registration_certificate":
            prompt = f"""This is an {doc_type} document, from the images return the following fields {",".join(data_dict[doc_type])}. Return data in the json form {{ "values": <value>, "missing_fields": ["field_1", "field_2"] }}, if the image is blurry and not visible return "blur" as true, else false. 
            Fetch the value of registration number from the document for the field `reg_num`, fetch the value of `vehicle_type` you can find its value in class of vehicle or vehicle class field in the image. Also make sure date value is separated by - and correct the date format to %Y-%m-%d or null,If there are multiple images with exact same keys then overwrite the values and dont return array of document data"""   
               
        else:
            prompt = f"""This is an {doc_type} document, from the images return the following fields {",".join(data_dict[doc_type])}. Return data in the json form {{ "values": <value>, "missing_fields": ["field_1", "field_2"] }}, if the image is blurry and not visible return "blur" as true, else false.
            make sure date value is separated by - and correct the date format to %Y-%m-%d or null,If there are multiple images with exact same keys then overwrite the values and dont return array of document data"""
        
        data = await gpt.send_images(image_paths=image_paths,prompt=prompt,response_model=model)
        
        for image_path in image_paths:
            try:
                if os.path.exists(image_path):
                    os.remove(image_path)
            except Exception as e:
                # print(f"Error removing file {image_path}: {e}")
                pass
        
        return await validate_data(data=data, doc_type=doc_type)

    
    elif extension == "pdf":
                raise INVALID_IMAGE_EXTENSION

    else:
                 raise INVALID_IMAGE_EXTENSION

async def partdata_serializer_controller(parts_data : str, vehicle_type: str = ""):
    parts_data_json = json.loads(parts_data)
    part_res = {
        "parts_name" : "categorized part name",
        "damage_type" : "categorized damage type"
    }
    
    # prompt_old = f"""
    #     read the json {parts_data_json} and return parts_data key with value of array of objects as {part_res} , 
    #     allowed parts name are {vehicle_category_wise_parts_data[vehicle_type] if vehicle_type != "" else vehicle_category_wise_parts_data["LMV"]}
    #     allowed damage types are {allowed_damage_types}
    #     do not repeat part name again if once added
    #     strictly only use the allowed parts name and damage types
    #     if you recieved parts_data_json values as null or none then add empty string in allowed damage types
    # """
    
    prompt_new = f"""
        Your task is carefully read this JSON (parts_data_json): {parts_data_json}, and create a field `parts_data` which will be a list of objects, where each object will strictly be in format (individual_obj) : {part_res}.
        The final respones should like:
        JSON
        `parts_data`: [{{
                "parts_name" : "categorized part name",
                "damage_type" : "categorized damage type"
            }}]
            
        Note:
        - I have provide below with `allowed_parts_name` and `allowed_damage_type`, and only use values from these in your response while creating the result.
        - Allowed parts name are {vehicle_category_wise_parts_data[vehicle_type] if vehicle_type != "" else vehicle_category_wise_parts_data["LMV"]}
        - Allowed damage types are {allowed_damage_types}
        - Strctly do not repeat any part again if added once
        - Strictly only use the allowed `parts_name` and `damage_types`
        - If you recieved parts_data_json values as null or none then return None as response
    """
    
    data = await gpt.send_text(parts_data_json, prompt_new) 

    return data

async def verify_doc_type(images: List[UploadFile], file_names: list):
    extension = images[0].filename.split('.')[-1].lower()
    allowed_image_extensions = {"jpg",'png','jpeg'}
    
    if extension in allowed_image_extensions:
        writer_tasks = [image_writer_normal(image) for image in images]

        image_paths = await asyncio.gather(*writer_tasks)
    else:
        raise HTTPException(detail= "unsupported file", status_code=500) 


    prompt1 = f"""
    You are an expert in document identification and verification. I will provide you with a series of images. Your task is to:

    1. Identify the Document Type: Determine the type of document shown in each image (e.g., Aadhaar card, PAN card, driver's license, estimate bill, odometer image, PIS report, prior policy document, registration certificate, claim form, etc.).
    2. Validity Assessment: Assess whether the image is a valid representation of the identified document type or if it represents a different document type.
    3. Return Structured Data: For each image, return the following structured data in JSON format:
        - image: The filename of the image.
        - document name: The identified document type from the provided dictionary keys.
        - data: A dictionary containing field names and their corresponding values from the identified document. If a field value cannot be determined, strictly assign null to that field.
    4. Unidentified Documents: If you cannot identify the document type, return the following structured data:
        - image: The filename of the image.
        - document name: "unidentified".
        - data: An empty dictionary.

        Strictly follow this JSON Structure:

        json
        "response": {{
            "image": "<image filename>",
            "document_name": "<identified document name>",
            "data": {{
                "field_name_1": "<value>",
                "field_name_2": "<value>",
            }}
        }}

    Notes:
    Choose the document name from these set of values {data_dict.keys()}.
    Select field names and values from {data_dict.items()}.
    select field names and values from {parts_dict["parts_data"]} for structuring parts_data field in Estimate bill. Find these fields values for all the vehicle parts mentioned in estimate bill. the parts_data field should be an array of objects.
    set the image value according to the document name identified. (e.g if document name is aadhaar_card then set image value as Aadhaar_Doc) same for all the documents. 
    Ensure that you do not provide any values for fields that cannot be identified; strictly use null.
    
    i am giving you a short summary of every document we want fetch details for your reference to identify the document type.

    Registration Certificate
    A Registration Certificate is an official document issued by a government authority that certifies the ownership of a vehicle. It contains essential details such as the vehicle's registration number, owner's name, and vehicle specifications.
    
    PAN Card
    The Permanent Account Number (PAN) Card is a unique identifier issued by the Income Tax Department of India. It is primarily used for tax purposes and is essential for financial transactions, including filing taxes, opening bank accounts, and making investments.
    
    Aadhaar Card
    The Aadhaar Card is a 12-digit unique identification number issued by the Unique Identification Authority of India (UIDAI). It serves as proof of identity and address, and is used for various services, including government welfare schemes, banking, and mobile connections.

    Driving License
    A Driving License is an official document that permits an individual to operate a motor vehicle. It includes the holder's personal information, photograph, and details about the types of vehicles they are authorized to drive. It is also used as a form of identification.

    Policy Document
    A Policy Document is a written agreement between an insurer and the insured that outlines the terms and conditions of an insurance policy. It includes details about coverage, exclusions, premiums, and the rights and responsibilities of both parties.

    Claim Form
    An Insurance Claim Form is a document submitted by the policyholder to the insurance company to request compensation for a loss or damage covered by the policy. It typically requires details about the incident, the insured item, and any supporting documentation.

    Estimate Bill
    An Insurance Claim Estimate Bill is a document that provides a detailed breakdown of the estimated costs associated with a claim. It is usually prepared by a service provider and submitted to the insurance company to facilitate the claims process.

    Prior Policy Document
    A Prior Policy Document refers to the insurance policy that was in effect before the current policy. It contains information about coverage, terms, and conditions that may be relevant for claims or policy continuity.

    PIS Report
    A PIS (Personal Identification System) Report is a document that verifies an individual's identity and is often used in banking or financial transactions. It may include personal details, transaction history, and other relevant information.

    Odometer Image
    An Odometer Image is a photograph or digital image of a vehicle odometer, which displays the total distance traveled by the vehicle. This image is often used in transactions involving vehicle sales or insurance claims to verify mileage.
    
    Cancelled Cheque
    It is a cheque that has be cancelled means no further transaction can be made using this cheque. A cancelled cheque typically has the word "CANCELLED" stamped or written across its face. it is used for account verification purposes.
    
    Important points to follow:

    -> Make sure date value is separated by - and correct the date format to (DD-MM-YYYY).
    -> Strictly add null in the fieldname if you dont find any relevant value for that fieldname.
    -> Strictly follow the defined result json structure above and all fieldnames are mandatory.
    -> Return the data as array of objects having image name, document name and that document data field and values for every unique document type that you received and identified.
    """

    prompt2 = f"""
    You are an expert in document identification and verification. I will provide you with a series of images. Your task is to:

    1. Identify the Document Type: Determine the type of document shown in each image (e.g., Aadhaar card, PAN card, driver's license, estimate bill, odometer image, PIS report, prior policy document, registration certificate, claim form, etc.).
    2. Validity Assessment: Assess whether the image is a valid representation of the identified document type or if it represents a different document type.
    3. Return Structured Data: For each image, return the following structured data in JSON format:
        - image: The filename of the image.
        - document name: The identified document type from the provided dictionary keys.
        - data: A dictionary containing field names and their corresponding values from the identified document. If a field value cannot be determined, strictly assign null to that field.
    4. Unidentified Documents: If you cannot identify the document type, return the following structured data:
        - image: The filename of the image.
        - document name: "unidentified".
        - data: An empty dictionary.

        Strictly follow this JSON Structure and dont change the field names of JSON for ["result", "image", "document_name", "data"]:

        json
        "result": [{{
            "image": "<image filename>",
            "document_name": "<identified document name>",
            "data": {{
                "field_name_1": "<value>",
                "field_name_2": "<value>",
            }}
        }}]

    Notes:
    Choose the document name from these set of values {data_dict.keys()}.
    Select field names and values from {data_dict.items()}.
    select field names and values from {parts_dict["parts_data"]} for structuring parts_data field in Estimate bill. Find these fields values for all the vehicle parts mentioned in estimate bill. the parts_data field should be an array of objects.
    set the image value according to the document name identified. (e.g if document name is aadhaar_card then set image value as Aadhaar_Doc) same for all the documents. 
    Ensure that you do not provide any values for fields that cannot be identified; strictly use null.
    Give response for every document only single time, make sure if 2 or more documents are of same document type strictly give response only for one single image, for rest duplicate images send: {{image: "unidentified", document name: "unidentified" , data: An empty dictionary }}. Most importantly remeber the sequence of images and send response based on sequence of image provided.
    make sure date value is separated by - and correct the date format to (DD-MM-YYYY) or null

    i am giving you a short summary of every document we want fetch details for your reference to identify the document type.

    Registration Certificate
    Look for {data_dict["registration_certificate"]} fields

    PAN Card
    Identify by the 10-digit alphanumeric PAN number. Look for {data_dict["pan_card"]} fields

    Aadhaar Card
    The Aadhaar Card is a 12-digit unique identification number. Look for {data_dict["aadhaar_card"]}

    Driving License
    A Driving License is an official document that permits an individual to operate a motor vehicle. It includes the holder's personal information, photograph, and details about the types of vehicles they are authorized to drive. Look for {data_dict["driving_license"]}

    Policy Document
    A Policy Document is a written agreement between an insurer and the insured that outlines the terms and conditions of an insurance policy. It contains these fields like {data_dict["policy_document"]}

    Claim Form
    An Insurance Claim Form is a document submitted by the policyholder to the insurance company to request compensation for a loss or damage covered by the policy. Look for {data_dict["claim_form"]} fields

    Estimate Bill
    An Insurance Claim Estimate Bill is a document that provides a detailed breakdown of the estimated costs associated with a claim. It is usually prepared by a service provider and submitted to the insurance company to facilitate the claims process.

    Prior Policy Document
    A Prior Policy Document refers to the insurance policy that was in effect before the current policy. It contains information about coverage, terms, and conditions that may be relevant for claims or policy continuity.

    PIS Report
    look for fields like {data_dict["prior_policy_document"]}

    Odometer Image
    An Odometer Image is a photograph or digital image of a vehicle odometer, which displays the total distance traveled by the vehicle. look for {data_dict["odometer_image"]}
    
    Cancelled Cheque
    It is a cheque that has be cancelled means no further transaction can be made using this cheque. A cancelled cheque typically has the word "CANCELLED" stamped or written across its face. Look for {data_dict["cancelled_cheque"]}
    
    Important points to follow:

    -> Make sure date value is separated by - and correct the date format to (DD-MM-YYYY).
    -> For Policy document, set 'nil_depreciation' 'consumable_coverage' value as 'NO' and "insured_declared_value","imposed_excess","compulsory_excess","voluntary_excess" as 0 (float) if not identified
    -> If 2 or more images document refer to same document type then dont return redundant result. all the list of results should be unique by document type
    -> Strictly add null in the fieldname if you dont find any relevant value for that fieldname.
    -> Strictly follow the defined result json structure above and all fieldnames are mandatory.
    -> Return the data as array of objects having image name, document name and that document data field and values for every unique document type that you received and identified.
    """

    new_prompt = f"""
    You are an expert in document identification and verification. I will provide you with a series of images and a list: `file_names`, which will have file_name of each image in same sequence as the images are provided. Your task is to:

    1. Identify the Document Type: Determine the type of document shown in each image (e.g., Aadhaar card, PAN card, driver's license, estimate bill, odometer image, PIS report, prior policy document, registration certificate, claim form, etc.).
    2. Validity Assessment: Assess whether the image is a valid representation of the identified document type or if it represents a different document type.
    3. Return Structured Data: For document, return the following structured data in JSON format:
        - document name: The identified document type from the provided dictionary keys.
        - data: A dictionary containing field names and their corresponding values from the identified document. If a field value cannot be determined, strictly assign null to that field.
        - keys: This will be list of `file_names` value of all images of this document type.
    4. Unidentified Documents: If you cannot identify the document type, return the following structured data:
        - document name: "unidentified".
        - data: An empty dictionary.
        - keys: This will be list of `file_names` value of all the unidentified images.

        Strictly follow this JSON Structure:

        json
        "response": {{
            "document_name": "<identified document name>",
            "data": {{
                "field_name_1": "<value>",
                "field_name_2": "<value>",
            }},
            "keys": [<image-1 filename>, <image-2 filename>],
        }}
        Note: Here the "response" will be list of object and each object will represent a single document.

    Notes:
    Choose the document name from these set of values {data_dict.keys()}.
    Select field names and values from {data_dict.items()}.
    select field names and values from {parts_dict["parts_data"]} for structuring parts_data field in Estimate bill. Find these fields values for all the vehicle parts mentioned in estimate bill. the parts_data field should be an array of objects.
    Ensure that you do not provide any values for fields that cannot be identified; strictly use null.
    
    Most Importantly, strictly follow the below mentioned procedure:
    -> You only have to create object of each document only once, even if multiple images of same are provided don't create multiple objects of the document, just append the `file_names` value in the field `keys`.
    -> For example: if images are provided in sequence like ["aadhaar-front", "aadhaar-back", "policy-1", "policy-2", "RC", "random/wrong"] with list file_names: ["img-1.jpg", "img-2.jpg", "img-3.jpg", "img-4.jpg", "img-5.jpg", "img-6.jpg"], then rember the sequence of images and list of file_names, and append `file_names` value in `keys` field, for example the field `keys` for aadhar document will be ["img-1.jpg", "img-2.jpg"], similarly for all the unidentified documents create one single object and append their `file_names` in `keys` field.
    -> Strictly use the below list of file_names for appending in keys of each document:
    -> List of `file_names`: {file_names}
    
    I am providing a brief summary of each document for your reference. The goal is to extract key details to accurately and identify the document type.

    Registration Certificate
    Look for {data_dict["registration_certificate"]} fields

    PAN Card
    Identify by the 10-digit alphanumeric PAN number. Look for {data_dict["pan_card"]} fields

    Aadhaar Card
    The Aadhaar Card is a 12-digit unique identification number. Look for {data_dict["aadhaar_card"]}

    Driving License
    A Driving License is an official document that permits an individual to operate a motor vehicle. It includes the holder's personal information, photograph, and details about the types of vehicles they are authorized to drive. Look for {data_dict["driving_license"]}

    Policy Document
    A Policy Document is a written agreement between an insurer and the insured that outlines the terms and conditions of an insurance policy. It contains these fields like {data_dict["policy_document"]}

    Claim Form
    An Insurance Claim Form is a document submitted by the policyholder to the insurance company to request compensation for a loss or damage covered by the policy. Look for {data_dict["claim_form"]} fields

    Estimate Bill
    An Insurance Claim Estimate Bill is a document that provides a detailed breakdown of the estimated costs associated with a claim. It is usually prepared by a service provider and submitted to the insurance company to facilitate the claims process.

    Prior Policy Document
    A Prior Policy Document refers to the insurance policy that was in effect before the current policy. It contains information about coverage, terms, and conditions that may be relevant for claims or policy continuity.

    PIS Report
    look for fields like {data_dict["prior_policy_document"]}

    Odometer Image
    An Odometer Image is a photograph or digital image of a vehicle odometer, which displays the total distance traveled by the vehicle. look for {data_dict["odometer_image"]}
    
    Cancelled Cheque
    It is a cheque that has be cancelled means no further transaction can be made using this cheque. A cancelled cheque typically has the word "CANCELLED" stamped or written across its face. Look for {data_dict["cancelled_cheque"]}
    
    
    Important points to follow:
    -> Strictly make sure if 2 or more documents/images are provided for same document type, then strictly give response with all data values for one single object for that document combining data from all other images of that document. 
    -> Strictly do not change anything in `file_names`, use the `file_name` for each document as it is as provided in List: `file_names`.
    -> Make sure date value is separated by - and correct the date format to (DD-MM-YYYY) or null
    -> Make sure date value is separated by - and correct the date format to (DD-MM-YYYY).
    -> Strictly add null in the fieldname if you dont find any relevant value for that fieldname.
    -> Strictly follow the defined result json structure above and all fieldnames are mandatory.
    -> Strictly Return the response as lsit of objects, each object will have three fields: `document_name`, `data` and `keys`.
    """
    
    data = await gpt.send_images(image_paths=image_paths,prompt=new_prompt)
    for image_path in image_paths:
        try:
            if os.path.exists(image_path):
                os.remove(image_path)
        except Exception as e:
            # print(f"Error removing file {image_path}: {e}")
            pass
    return data


async def get_vehicle_number_details(images: List[UploadFile]):
    extension = images[0].filename.split('.')[-1].lower()
    allowed_image_extensions = {"jpg",'png','jpeg'}
    
    if extension in allowed_image_extensions:
        writer_tasks = [image_writer_normal(image) for image in images]

        image_paths = await asyncio.gather(*writer_tasks)
    else:
        raise HTTPException(detail= "unsupported file", status_code=500)
    
    prompt = f"""
    These are some images of a vehicle number plate.
    I want you to fetch the vehicle number from the vehicle plate
    Return the data as a json response in this format:

        {{
            "number": <value>
        }}
    
    Note:
    Strictly Strip any blank spaces present in the prefix, suffix or in between the vehicle number.
    If you did not find any car number in all the images provided to you, then Strictly only return "message" as "not found" in the response. 
    If the image is blurry and not visible return "blur" as true, else false.
    If you find that images have differet vehicle number's then return "matched" as false, else true and add this field in response json.
    """

    data = await gpt.send_images(image_paths=image_paths,prompt=prompt)
    for image_path in image_paths:
        try:
            if os.path.exists(image_path):
                os.remove(image_path)
        except Exception as e:
            # print(f"Error removing file {image_path}: {e}")
            pass
    return data



async def get_engine_number_details(images: List[UploadFile]):
    extension = images[0].filename.split('.')[-1].lower()
    allowed_image_extensions = {"jpg",'png','jpeg'}
    
    if extension in allowed_image_extensions:
        writer_tasks = [image_writer_normal(image) for image in images]

        image_paths = await asyncio.gather(*writer_tasks)
    else:
        raise HTTPException(detail= "unsupported file", status_code=500)
    
    prompt = f"""
    These are some images of a vehicle engine number.
    I want you to fetch vehicle engine number from these images
    Return the data as a json response in this format:

        {{
            "engine_number": <value>
        }}
    
    Note:
    Strictly Strip any blank spaces present in the prefix, suffix or in between the engine number.
    If you did not find any engine number in all the images provided to you, then Strictly only return "message" as "not found" in the response. 
    If the image is blurry and not visible return "blur" as true, else false.
    If you find that images have differet vehicle engine number's then return "matched" as false, else true and add this field in response json.
    """

    data = await gpt.send_images(image_paths=image_paths,prompt=prompt)
    for image_path in image_paths:
        try:
            if os.path.exists(image_path):
                os.remove(image_path)
        except Exception as e:
            # print(f"Error removing file {image_path}: {e}")
            pass
    return data


async def fetch_city_tier(city: str):
    path = "app/tmp/Screenshot from 2024-09-08 13-34-11.png"

    prompt = f"""
    here is the image of all the cities names of india that falls in catagory A, B, C.
    search and tell me that {city} falls into which catagory in the image.
    if you do not find the name in catagory A and B then it belongs to catagory C.

    give me the json string response  as:
        if the city belongs to catagory A. then give me the response as:- {{"tier": "tierA"}}
    
        or 

        if the city belongs to catagory B. then give me the response as:- {{"tier": "tierB"}}

        or 

        if the city belongs to catagory C. then give me the response as:- {{"tier": "tierC"}}
    
    """

    return await gpt.send_image(image_path=path, prompt=prompt)


async def fetch_vehicle_type(maker_name, model_name):
    text = f"""
        makers_name = {maker_name}
        model_name = {model_name}
    """
    prompt = f"""
        Here is the Information of a vehicle Maker company name and Vehicle Model name in text form.
        You have to Find out that this vehicle falls in which catagory mentioned below:-

        1. Two Wheeler geared
        2. Two Wheeler gearless
        3. Four Wheeler

        if vehicle falls in Two Wheeler geared , then return a JSON in response as {{'vehicle_type': 'MCWG'}}
        if vehicle falls in Two Wheeler gearless , then return a JSON in response as {{'vehicle_type': '2WN'}}

        the vehicle model will fall in either of these catagory mentioned
    """
    return await gpt.send_text(text=text, prompt=prompt)



async def fetch_email_data(subject: str, body: str, flag: str, quoted_text: str):

    text = f"""
    email subject: {subject}
    
    email_body: {body}

    quoted_text:  {quoted_text}
    """
    
    ro_id_mapping = await fetch_ro_data()
    if flag == "Claim_Initiation":
        prompt = f"""
            Here is the information of an email containing subject and email body text.

            Your task is to extract these fields from the email body. This is the example format
                name_of_the_insured : VANDANA MANOHAR , type: (string)
                mobile_no : 9999999999 , type: (integer)
                insured_email: NA , type: (string)
                policy_issuing_office : 9020900 , type: (string)
                policy_number : 0209003123P115805268  , type: (string)
                pol_period : 27/02/2024 To 26/02/2027 , type: (string)
                date_of_loss : 17/09/2024 22:30[24Hrs] type : (date format: YYYY-MM-DDTHH:MM)
                claim_no : 0209003124C077693001 , type: (string) 
                claim_servicing_office : BO 7 JAIPUR(140307), type: (string)
                vehicle_particulars : NEW , type: (string)
                place_of_loss : identify the address from email body , type: (string)
                city_tier: identify the name of the city mentioned in `place_of_loss`, and return it as type(string), if not able to identify return "".
                nature_of_loss : Accident External Means , type: (string)
                estimated_loss :Rs 58000 /-, type (float)
                ro_id: type(str), default = `Other`
                garage_name : NA, type (string)
                garage_email: [], type (list[str])
                garage_address: NA, type (string)
                garage_contact_no : [], type: (list[integer])
                ro_contact : 9999999999, (type int)

            return the response as JSON dictionary in this format:
                {{
                    "Flag": "Claim_Initiation", 
                    "data": <extracted_data>
                }}

            Note:
            - For field `ro_id`  the value will be type(str) and will be from dict having structure like {{"ro_id: "the state it belongs to}}, ro_id_mapping: {ro_id_mapping}, these are regional office of each state of India, so based of these possible `ro_id`, you have to determine that the city which is mentioned in the value `claim_servicing_office` belongs to which state of India and then set the `ro_id` value based on that. For eg, if `claim_servicing_office` = BO 8 Kanpur, then `ro_id` will be = "lucknow", as kanpur is in Uttar-Pradesh.
            - If garage_name and garage_address are present together like (garage_name_and_address), separate them in two different fields as garage_name and garage_address. garage_contact_no should also be strictly of type list[int], even if single number is present.
            - Strictly return all the fields with default values even if you cant find any value for a field.
        """
    elif flag == "Submit_Document":
        prompt = f"""
        Here is the information of an email containing subject and email body text. Your task is to extract claim number as `claim_no` and policy number as `policy_no` and vehicle number as vehicle_no' from email body and return these field in "data" field in mentioned JSON format below. Also return Flag: "Submit_Document" 
        return the response as JSON dictionary in this format:
            {{
                "Flag": "Submit_Document", 
                "data": <data>
            }}
        Note:
        - Strictly Return values in type(string) and return the fields with default as empty string ("") if you cannot find value for that field.  
        """
    else:
        prompt = f"""
            Here is the information of an email containing subject and email body text.

            Your task is to identify the type to which this email data belongs.
            Here are the email types: - 
            - Claim_Initiation
            - Claim_Settled
            - Submit_Document
            - Other
            
            1. Strictly check if the email `subject` contains the keyword: "Payment Advice", then only identify them as Claim_Settled return the Flag as "Claim_Settled" and data as null, else dont consider it of Claim_Settled.

            2. if identified type is Claim_Initiation, then extract these fields from the email body. This is the example format
                name_of_the_insured : VANDANA MANOHAR , type: (string)
                mobile_no : 9999999999 , type: (integer)
                insured_email: NA , type: (string)
                policy_issuing_office : 9020900 , type: (string)
                policy_number : 0209003123P115805268  , type: (string)
                pol_period : 27/02/2024 To 26/02/2027 , type: (string)
                date_of_loss : 17/09/2024 22:30[24Hrs] type : (date format: YYYY-MM-DDTHH:MM)
                claim_no : 0209003124C077693001 , type: (string) 
                claim_servicing_office : BO 7 JAIPUR(140307), type: (string)
                vehicle_particulars : NEW , type: (string)
                place_of_loss : identify the address from email body , type: (string)
                city_tier: identify the name of the city mentioned in `place_of_loss`, and return it as type(string), if not able to identify return "".
                nature_of_loss : Accident External Means , type: (string)
                estimated_loss :Rs 58000 /-, type (float)
                ro_id: type(str), default = `Other`
                garage_name : NA, type (string)
                garage_email: [], type (list[str])
                garage_address: NA, type (string)
                garage_contact_no : [], type: (list[integer])
                ro_contact : 9999999999, (type int)

            3. if identified type is Submit_Document then extract claim number as `claim_no` and policy number as `policy_no` and vehicle number as 'vehicle_no' from email body and return it in "data" in mentioned JSON below, if value does not exists return null for that field and return Flag with value as "Submit_Document". Return values in type(string)
            
            4. else set indentifield type as Other and set Flag field value as "Other"

            return the response as JSON dictionary in this format:

                {{
                    "Flag": <value>, 
                    "data": <data>
                }}

            Note:
            - For field `ro_id`  the value will be type(str) and will be from dict having structure like {{"ro_id: "the state it belongs to}}, ro_id_mapping: {ro_id_mapping}, these are regional office of each state of India, so based of these possible `ro_id`, you have to determine that the city which is mentioned in the value `claim_servicing_office` belongs to which state of India and then set the `ro_id` value based on that. For eg, if `claim_servicing_office` = BO 8 Kanpur, then `ro_id` will be = "lucknow", as kanpur is in Uttar-Pradesh.
            - If garage_name and garage_address are present together like (garage_name_and_address), separate them in two different fields as garage_name and garage_address. garage_contact_no should also be strictly of type list[int], even if single number is present.
            - Strictly return all the fields with default values even if you cant find any value for a field.
            - Extract vehicle no type(string), policy no type(string) from quoted text if found else set null.
        """
        
    return await gpt.send_text(text=text, prompt=prompt)


async def get_email_attachments_data(images : List[UploadFile]):

    writer_tasks = [image_writer_normal(image) for image in images]
    image_paths = await asyncio.gather(*writer_tasks)
        
    prompt = f"""
    You are an expert in extracting value from images, your task is to find claim number as `claim_number` from the provided images. 
    the claim number should be on bottom left as "claim#" and number underneath that.
    Carefully go through entire document to fetch the values, If exact same key name for the field cannot be found try to fetch similar names like for for `claim_number` keys like: ["claim no"] can also be used.
    Strictly the claim number should be extracted with 100 percent accuracy.
    -   Carefully go through the image and retrieve the values accurately.
    -   Strictly Return the data in JSON format as {{"claim_number": <value>}}
    -   Ensure value is in type(string)
    -   If you cannot fetch any value return Null for that field
    """
    
    data = await gpt.send_images(image_paths=image_paths,prompt=prompt)
            
    for image_path in image_paths:
        try:
            if os.path.exists(image_path):
                os.remove(image_path)
        except Exception as e:
            # print(f"Error removing file {image_path}: {e}")
            pass


    return data



async def get_claim_details_image(image: UploadFile):
    extension = image.filename.split('.')[-1].lower()
    allowed_extensions = {"jpg",'png','jpeg'}
    if extension not in allowed_extensions:
        raise INVALID_IMAGE_EXTENSION

    file_path = await image_writer_normal(image)
    
    prompt = f"""
        Your task is to extract the claim details from the provided image and return the data strictly in the correct JSON structure.
        JSON structure:
        {{
            "name_of_the_insured" : <value>, type: (string)
            "policy_number" : <value>, type: (string)
            "date_of_loss" : <value>, type : (date format: YYYY-MM-DDTHH:MM)
            "claim_no" : <value>, type: (string)
            "place_of_loss" : <value>, type: (string)
            "nature_of_loss" : <value>, type: (string)
            "garage_name" : <value>, type: (string)
            "garage_address": <value>, type: (string)
            "garage_contact_no" : <value>, type: (list[integer])
        }}
        
        Note:
        - Strictly the field type mentioned in the JSON structure, return null for the field which is not present in the image.
        - Strictly fetch the fields `policy_number` and `claim_no` correctly without any mistakes. Make sure not to confuse between 0-8, 1-7, 3-8, 0-9 etc. These fields should be fetched with 100 percent accuracy.
        - for field `name_of_the_insured` use the value of insured name from the image, 
        - for field `date_of_loss` use the value of loss date from the image and strictly keep it in format YYYY-MM-DDTHH:MM
        - for field `place_of_loss` use the loss location from the image, for field `nature_of_loss` use loss nature value of the image. Strictly make sure to return the value for `place_of_loss` in English(a-z, A-Z) text only.
        - for field `garage_name`, `garage_address` and `garage_contact_no` use the values of workshop name, address and phone no. garage_contact_no should strictly be of type list[int], even if single number is present.
    """
    

    data = await gpt.send_image(image_path=file_path,prompt=prompt)
    
    claim_data = ClaimDataCreate(**data)
    
    if os.path.exists(file_path):
        os.remove(file_path)

    return claim_data.model_dump()


async def get_claim_details_from_text(text: str): 
    ro_id_mapping = await fetch_ro_data()
    prompt = f"""
        Your task is to extract the claim details from the provided text and return the data strictly in the correct JSON structure.
        JSON structure:
        {{
            "name_of_the_insured" : <value>, type: (string)
            "mobile_no" : <value>, type: (integer)
            "insured_email": <value> , type: (string)
            "policy_number" : <value>, type: (string)
            "claim_no" : <value>, type: (string)
            "place_of_loss" : <value>, type: (string)
            "nature_of_loss" : <value>, type: (string)
            "garage_name" : <value>, type: (string)
            "garage_email" : <value>, type: (list[string]) 
            "garage_address": <value>, type: (string)
            "garage_contact_no" : <value>, type: (list[integer])
            "date_of_loss" : <value>, type : (date format: YYYY-MM-DDTHH:MM)
            "policy_issuing_office" : <value> , type: (string)
            "pol_period" : 27/02/2024 To 26/02/2027 , type: (string)
            "claim_servicing_office" : example: BO 7 JAIPUR(140307), type: (string)
            "vehicle_particulars" : <value>, type: (string)
            "city_tier": identify the name of the city mentioned in `place_of_loss`, and return it as type(string), if not able to identify return "".
            "estimated_loss" : default (0), type (float)
            "ro_id": type(str), default = `Other`
            "ro_contact" : <value>, (type int)
        }}
        
        Note:
        - Strictly follow the field type mentioned in the JSON structure.
        - Strictly fetch the fields `policy_number` and `claim_no` correctly without any mistakes. Make sure not to confuse between 0-8, 1-7, 3-8, 0-9 etc. These fields should be fetched with 100 percent accuracy.
        - Strictly make sure to return the value for `place_of_loss` in English(a-z, A-Z) text only.  
        - If garage_name and garage_address are present together like (garage_name_and_address), separate them in two different fields as garage_name and garage_address. garage_email should strictly be list of string even if single email is provided. Garage contact no should also be strictly of type list[int], even if single number is present.
        - For field `ro_id`  the value will be type(str) and will be from dict having structure like {{"ro_id: "the state it belongs to}}, ro_id_mapping: {ro_id_mapping}, these are regional office of each state of India, so based of these possible `ro_id`, you have to determine that the city which is mentioned in the value `claim_servicing_office` belongs to which state of India and then set the `ro_id` value based on that. For eg, if `claim_servicing_office` = BO 8 Kanpur, then `ro_id` will be = "lucknow", as kanpur is in Uttar-Pradesh.
        - Strictly return none for the fields if you cant find any value for that field.
    """
    

    data = await gpt.send_text(text=text,prompt=prompt)

    claim_data = ClaimDataCreate(**data)

    return claim_data.model_dump()


async def fetch_ro_data():
    url: str = f"{ENV_PROJECT.MANAGEMENT_SERVICE_URL}api/v1/extraction/fetch/ro/3fe11975-2ee4-476a-b6a9-0fc076bbf4eb"
    headers = {
        "accept": "application/json"
    }
    response = await areq.get_request(endpoint=url, headers=headers)
    return response