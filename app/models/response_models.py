from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Literal
from datetime import date

class PartData(BaseModel):
    HSN_sac: str = Field(description="HSN/SAC code of the part, if not available place empty string like this ''")
    part_name: str = Field(description="Name of the part, if not available place empty string like this ''")
    part_type: Literal["Plastic", "Nylon", "Metal", "Fiber_Glass", "Glass", "Rubber", "Other"] = Field(description="Type of the part, if not available place empty string like this ''")
    part_service_type: str = Field(description="Service type of the part, if not available place empty string like this ''")
    part_quantity: int = Field(description="Quantity of the part, if not available place 0")
    part_total: float = Field(description="Total cost of the part, if not available place 0.0")
    part_claim_value: float = Field(description="Claim value of the part, if not available place 0.0")
    part_dep_perc: Literal[0, 30, 40, 50] = Field(description="Depreciation percentage of the part, if not available place 0")
    part_gst_perc: Literal[0, 5, 12, 18, 28] = Field(description="GST percentage of the part, if not available place 0")
    paint_dep_perc: Literal[0, 5, 12, 18, 28] = Field(description="Paint depreciation percentage, if not available place 12.5")
    labour_gst_perc: Literal[0, 5, 12, 18, 28] = Field(description="Labour GST percentage, if not available place 0")
    labour_opening: float = Field(description="Labour opening cost, if not available place 0.0")
    labour_repairing: float = Field(description="Labour repairing cost, if not available place 0.0")
    labour_painting: float = Field(description="Labour painting cost, if not available place 0.0")
    total_final_amt: float = Field(description="Total final amount, if not available place 0.0")

class EstimateBillValues(BaseModel):
    customer_name: str = Field(description="Name of the customer, if not available place empty string like this ''")
    dealer_name: str = Field(description="Name of the dealer, if not available place empty string like this ''")
    dealer_workshop_address: str = Field(description="Address of the dealer workshop, if not available place empty string like this ''")
    total_part_estimation_cost: float = Field(description="Total part estimation cost, if not available place 0.0")
    labour_estimation_cost: float = Field(description="Labour estimation cost, if not available place 0.0")
    paint_estimation_cost: float = Field(description="Paint estimation cost, if not available place 0.0")
    date_of_invoice: str = Field(description="Date of the invoice,format (YYYY-MM-DD) if not available place empty string like this ''")
    parts_data: List[PartData] = Field(description="List of part data, if not available place an empty list like this []")

class EstimateBillResponse(BaseModel):
    values: EstimateBillValues = Field(description="Estimate bill values, if not available place an empty object like this {}")
    missing_fields: List[str] = Field(description="List of missing fields, if not available place an empty list like this []")
    blur: bool = Field(description="Blur status, if not blur place false")

class InvoiceItem(BaseModel):
    sno : int = Field(description="Serial number of the part")
    hsn_sac: str = Field(description="HSN/SAC code of the item, if not available place empty string like this ''")
    particulars: str = Field(description="Description or name of the part, if not available place empty string like this ''")
    part_type: Literal["Plastic", "Nylon", "Metal", "Fiber_Glass", "Glass", "Rubber", "Other"] = Field(description="Type of the part (Metal, Glass, Plastic, etc.), if not available place empty string like this ''")
    quantity: float = Field(description="Quantity of the part, if not available place 0.0")
    rate: float = Field(description="Price of a single unit without tax, if not available place 0.0")
    part_dep_perc: Literal[0, 30, 40, 50] = Field(description="Depreciation percentage of the part, if not available place 0.0")
    part_gst_perc: Literal[0, 5, 12, 18, 28] = Field(description="GST percentage of the part, if not available place 0.0")
    salvage: float = Field(description="Salvage value, if not available place 0.0")
    labour_opening: float = Field( description="Labour opening cost, if not available place 0.0")
    labour_painting: float = Field( description="Labour painting cost, if not available place 0.0")
    labour_repairing: float = Field( description="Labour repairing cost, if not available place 0.0")
    paint_dep_perc: Literal[0, 5, 12, 18, 28] = Field( description="Paint depreciation percentage, if not available place 12.5")    
    labour_gst_perc: Literal[0, 5, 12, 18, 28] = Field(description="Labour GST percentage, if not available place 0.0")
    total_final_amt: float = Field(description="Total amount including all taxes, if not available place 0.0")


class InvoiceValues(BaseModel):
    invoice_no: str = Field(description="Invoice number, if not available place empty string like this ''")
    invoice_date: str = Field(description="Invoice date in YYYY-MM-DD format, if not available place empty string like this ''")
    parts: List[InvoiceItem] = Field(description="List of parts and services, if not available place an empty list like this []")
    final_labour_invoice_amount: float = Field(description="Final labour invoice amount, if not available place 0.0")
    final_paint_invoice_amount: float = Field(description="Final paint invoice amount, if not available place 0.0")
    final_parts_invoice_amount: float = Field(description="Final parts invoice amount, if not available place 0.0")
    grand_total: float = Field(description="Grand total amount, if not available place 0.0")
    

class InvoiceExtractionResponse(BaseModel):
    values: InvoiceValues = Field(description="Extracted invoice values, if not available place an empty object like this {}")
    missing_fields: List[str] = Field(description="List of missing fields, if not available place an empty list like this []")
    blur: bool = Field(description="Blur status, if not blur place false")

