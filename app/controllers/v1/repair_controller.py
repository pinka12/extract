import asyncio
import os
import json
from app.modules.gpt.gpts import gpt
from app.utils.image_writer import image_writer_normal
from fastapi.exceptions import HTTPException
from app.models.invoice import ComprehensiveInvoiceModel, InvoiceItem
from app.models.response_models import InvoiceExtractionResponse
from app.utils.enums import parts_dict

async def extract_invoice_controller(images): 
    extension = images[0].filename.split('.')[-1].lower()
    allowed_image_extensions = {"jpg", 'png', 'jpeg'}
    
    writer_tasks = []

    for image in images:
        if extension in allowed_image_extensions:
            writer_tasks.append(image_writer_normal(image))
        else:
            raise HTTPException(detail="unsupported file", status_code=500) 

    image_paths = await asyncio.gather(*writer_tasks)

    invoice = ComprehensiveInvoiceModel().model_dump()

    prompt = f"""
        You are an expert in extracting information from vehicle parts invoices. Your task is to extract detailed information from a vehicle parts invoice table that includes parts and potential labor charges. The invoice data will be structured in a table format.
        take you time to process the image and extract the data.
        
        Extract the fields from this invoice document as pydantic schema provided:
        According to the particulars fetched Identify the part name belongs to which part_type.
    

        Ensure to capture all relevant data even if parts and labour details are not in a clear table format. Iterate through the document to extract this information precisely.If the document is blurry or unreadable, return {{ "blur": true }}; otherwise, {{ "blur": false }}.
        For field `rate` strictly use the value as price of single unit of that part which does not include any tax amount. Don't add any additional amount in that field from your end. For field `total_final_amt`, store the total amount for each part including all taxes. The table in image might have different column names, for example for field `rate` the table might have names from ["unit", "rate", "unit-price", "unit-value"].
        Make sure that `particulars` for each part should strictly and always be in English language (a-z, A-Z only)
        Make sure to fetch parts and labour data completely and accurately.
        Strictly follow these value types:-
        - If Salvage is not found then strictly add default value as int(0).
        - Verify that rate and total_final_amt are close to each other else use same rate for both
    """

    prompt2 = f"""
        Task: Extract detailed information from a car parts invoice table that includes parts and potential labor charges. Input Format:
        The invoice data will be structured in a table format with the following columns for each part:

        S.No: Serial number of the part
        Part Name: Name of the car part
        Price: Cost of the part
        GST: Goods and Services Tax percentage
        Depreciation: Depreciation percentage
        Part Type: Material type of the part (e.g., Metal, Glass, Rubber)
        Labour Charges: Optional column for any labor charges associated with repairs


        Example Input:
            1 metal hood 9856 12% 5% Metal 600
            2 metal screw 9856 12% 5% Metal 600
            3 headlight 9856 12% 5% Glass 600
            4 wipers 9856 12% 5% Rubber 600
            5 metal right front door 9856 12% 5% Metal 600
            6 labour charges (repairing) 8955 12% 98562
        
         Instructions:
            Identify and extract each part's details including:
                HSN Sac (type string)
                Serial Number (type string)
                Part Name (type string)
                Price (type float)
                GST Rate (type float)
                Depreciation Rate (type float)
                Part Type (type string) these are the valid part types {parts_dict["part_types"]}
            If present, also extract details for any labor charges.
            Present the extracted information in a structured format, such as a list or table.

        Desired Output Format:
            return the parts data as JSON data format as list of objects in data field.
        
        Note:
        - If you do not find any parts data listing fields, then return all the fields values as default. 0 for integer fields and '' for string fields

    """
        
    build_invoice = invoice
    blur_flag = False  # Flag to check if any image is blurry
    data = None  # Initialize data to prevent reference before assignment

    try:
        data = await gpt.send_images(image_paths=image_paths, prompt=prompt, response_model=InvoiceExtractionResponse)
        
        if isinstance(data, str):
            data = json.loads(data)
        
        values = data.get("values", None)
        
        if isinstance(values, str):
            values = json.loads(values)
            
        if values:
            for key in values.keys():
                if build_invoice.get(key, None) is None and key not in {"parts", "labour"}:
                    value = values.get(key, build_invoice.get(key))
                    if value is not None:
                        build_invoice[key] = value
                elif key in {"parts"}:
                    build_invoice[key] = []
                    if isinstance(values.get(key, []), list):
                        build_invoice[key].extend(values.get(key, []))
                    elif isinstance(values.get(key, ""), str):
                        build_invoice[key].append(json.loads(values.get(key)))
                    elif isinstance(values.get(key, {}), dict):
                        build_invoice[key].append(values.get(key))
        else:
            build_invoice = None 
                       
        # If any image is blurry, set the blur flag to True
        blur_flag = False
        if data.get("blur", False):
            blur_flag = True

    except Exception as e:
        # print(f"Error while processing images: {e}")
        pass
        

    # Clean up files
    for image_path in image_paths:
        try:
            if os.path.exists(image_path):
                os.remove(image_path)
        except Exception as e:
            # print(f"Error removing file {image_path}: {e}")
            pass

    response = {
        "blur": blur_flag,
        "values" : build_invoice
    }

    return response
